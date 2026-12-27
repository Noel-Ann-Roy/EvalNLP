"""
  python -m scripts.reset_prompt_attempts                      # just show the question settings
  python -m scripts.reset_prompt_attempts you@example.com      # clear that user's attempts
  python -m scripts.reset_prompt_attempts --all                # clear everyone's attempts
"""
import sys

from app.core.database import SessionLocal
from app.models import user, question, evaluation, follow_up, interview_session, prompt_attempt  # noqa: F401
from app.models.prompt_attempt import PromptAttempt
from app.models.question import Question
from app.models.user import User

db = SessionLocal()
try:
    print("Prompt questions in the database:")
    for q in db.query(Question).filter(Question.question_type == "prompt_image").all():
        cfg = q.config or {}
        has_details = bool(cfg.get("details"))
        print(f"  id={q.id}  {q.title}: floor={cfg.get('floor')} ceiling={cfg.get('ceiling')} "
              f"details={'YES (%d)' % len(cfg['details']) if has_details else 'NO  <- old scoring, rerun calibrate + seed'}")

    arg = sys.argv[1] if len(sys.argv) > 1 else None
    if arg:
        query = db.query(PromptAttempt)
        if arg != "--all":
            u = db.query(User).filter(User.email == arg).first()
            if u is None:
                raise SystemExit(f"No user with email {arg}")
            query = query.filter(PromptAttempt.user_id == u.id)
        n = query.delete(synchronize_session=False)
        db.commit()
        print(f"Cleared {n} attempt(s). Tries reset.")
finally:
    db.close()