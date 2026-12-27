"""
Prompt-image questions: three tries per user, generation runs in a background
worker (one at a time, so the machine is never asked to hold two diffusion runs).
"""
import re
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.prompt_attempt import PromptAttempt
from app.models.question import Question

STATIC = Path(__file__).resolve().parents[2] / "static" / "prompt_images"
ATTEMPTS_DIR = STATIC / "attempts"
DEFAULT_MAX_ATTEMPTS = 3
STALE_AFTER = timedelta(minutes=10)

_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="promptgen")
# The image model's safety checker is switched off, so reject obviously explicit prompts.
_BLOCKED = re.compile(r"\b(nude|naked|nsfw|porn\w*|erotic|explicit|gore)\b", re.IGNORECASE)


def _log(msg: str) -> None:
    print(f"[promptgen {time.strftime('%H:%M:%S')}] {msg}", flush=True)


class PromptError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def get_prompt_question(db: Session, question_id: int) -> Question:
    q = db.get(Question, question_id)
    if q is None or q.question_type != "prompt_image":
        raise PromptError(404, "Prompt question not found")
    return q


def _max_attempts(q: Question) -> int:
    return int((q.config or {}).get("max_attempts", DEFAULT_MAX_ATTEMPTS))


def _expire_stale(db: Session, user_id: int, question_id: int) -> None:
    """A pending try older than 10 minutes was interrupted (e.g. server restart); free it."""
    cutoff = datetime.utcnow() - STALE_AFTER
    pending = db.query(PromptAttempt).filter(
        PromptAttempt.user_id == user_id, PromptAttempt.question_id == question_id,
        PromptAttempt.status == "pending",
    ).all()
    changed = False
    for a in pending:
        created = a.created_at.replace(tzinfo=None) if a.created_at else None
        if created and created < cutoff:
            a.status = "failed"
            a.error = "Generation was interrupted. This try was not counted."
            changed = True
    if changed:
        db.commit()


def get_state(db: Session, user_id: int, q: Question) -> dict:
    _expire_stale(db, user_id, q.id)
    attempts = (
        db.query(PromptAttempt)
        .filter(PromptAttempt.user_id == user_id, PromptAttempt.question_id == q.id)
        .order_by(PromptAttempt.id)
        .all()
    )
    used = sum(1 for a in attempts if a.status != "failed")
    maximum = _max_attempts(q)
    scores = [a.match_percent for a in attempts if a.status == "done" and a.match_percent is not None]
    return {
        "question_id": q.id,
        "title": q.title,
        "prompt_text": q.prompt_text,
        "reference_image": q.reference_image,
        "max_attempts": maximum,
        "attempts_used": used,
        "attempts_remaining": max(0, maximum - used),
        "best_match": max(scores) if scores else None,
        "attempts": attempts,
    }


def start_attempt(db: Session, user_id: int, q: Question, prompt_text: str) -> PromptAttempt:
    text = prompt_text.strip()
    if len(text) < 3:
        raise PromptError(422, "Write at least a few words.")
    if _BLOCKED.search(text):
        raise PromptError(422, "That prompt isn't allowed. Describe the image you see.")

    _expire_stale(db, user_id, q.id)
    rows = db.query(PromptAttempt).filter(
        PromptAttempt.user_id == user_id, PromptAttempt.question_id == q.id
    ).all()
    if any(a.status == "pending" for a in rows):
        raise PromptError(409, "Your previous try is still generating. Wait for it to finish.")
    used = sum(1 for a in rows if a.status != "failed")
    if used >= _max_attempts(q):
        raise PromptError(409, "No tries left for this question.")

    attempt = PromptAttempt(
        user_id=user_id, question_id=q.id, attempt_number=used + 1,
        prompt_text=text, status="pending",
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    _executor.submit(_run, attempt.id)
    return attempt


def _run(attempt_id: int) -> None:
    db = SessionLocal()
    t0 = time.time()
    try:
        a = db.get(PromptAttempt, attempt_id)
        q = db.get(Question, a.question_id)
        cfg = q.config or {}
        _log(f"attempt {attempt_id}: loading models (the first one after a restart can take a minute)")
        # Imported here so the web server starts fast and loads the models on first use only.
        from app.prompt_image.generator import generate_image
        from app.prompt_image.similarity import score_attempt

        img = generate_image(a.prompt_text, int(cfg["seed"]))
        _log(f"attempt {attempt_id}: image generated after {time.time() - t0:.0f}s")
        ATTEMPTS_DIR.mkdir(parents=True, exist_ok=True)
        name = f"u{a.user_id}_q{a.question_id}_a{a.id}.png"
        img.save(ATTEMPTS_DIR / name)

        reference = Image.open(STATIC / Path(cfg["reference_image"]).name).convert("RGB")
        result = score_attempt(reference, img, cfg)
        _log(f"attempt {attempt_id}: scored {result} after {time.time() - t0:.0f}s")
        a.match_percent = result["match_percent"]
        a.image_url = f"/static/prompt_images/attempts/{name}"
        a.status = "done"
        db.commit()
    except Exception as exc:  # the try is not counted, so the student can retry
        _log(f"attempt {attempt_id}: FAILED\n{traceback.format_exc()}")
        db.rollback()
        a = db.get(PromptAttempt, attempt_id)
        if a is not None:
            a.status = "failed"
            a.error = f"Generation failed ({type(exc).__name__}). This try was not counted."
            db.commit()
    finally:
        db.close()