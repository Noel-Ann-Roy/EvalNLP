"""
Adds (or refreshes) the two Prompt Generation questions using the reference images
and calibration produced by scripts.prompt_calibrate. Safe to re-run.
Usage (venv active, from D:\\evalnlp):  python -m scripts.seed_prompt_questions
"""
import json
from pathlib import Path

from app.core.database import SessionLocal
from app.models import user, question, evaluation, follow_up, interview_session, prompt_attempt  # noqa: F401
from app.models.question import Question

STATIC = Path("static/prompt_images")
calib = json.loads((STATIC / "calibration.json").read_text())

INTRO = ("Look at the image. Write a prompt that makes an AI image model recreate it as closely as you can. "
         "Describe the subject, setting, colours, lighting and style. You have 3 tries, and your best match counts.")

QUESTIONS = [
    {"key": "q1", "title": "Prompt Challenge 1", "seed": 7,
     "gold_prompt": "a red bicycle leaning against a brick wall at sunset, warm golden light, photograph"},
    {"key": "q2", "title": "Prompt Challenge 2", "seed": 21,
     "gold_prompt": "a cozy wooden cabin in a snowy pine forest at night, glowing windows, starry sky, digital painting"},
]

db = SessionLocal()
try:
    for item in QUESTIONS:
        ref = STATIC / f"{item['key']}_reference.png"
        if not ref.exists():
            raise SystemExit(f"Missing {ref}. Run scripts.prompt_calibrate first.")
        c = calib[item["key"]]
        config = {
            "reference_image": f"/static/prompt_images/{ref.name}",
            "seed": item["seed"], "gold_prompt": item["gold_prompt"],
            "floor": c["floor"], "ceiling": c["ceiling"], "power": c.get("power", 2.0),
            "max_attempts": 3,
        }
        for k in ("details", "detail_tau", "detail_floor", "detail_ceiling", "detail_weight"):
            if k in c:
                config[k] = c[k]
        row = db.query(Question).filter(Question.title == item["title"]).first()
        if row is None:
            db.add(Question(title=item["title"], question_type="prompt_image", prompt_text=INTRO,
                            domain="Prompt Generation", rubric=None, test_cases=None, config=config))
            print("Added", item["title"])
        else:
            row.prompt_text, row.domain, row.question_type, row.config = INTRO, "Prompt Generation", "prompt_image", config
            print("Updated", item["title"])
    db.commit()
finally:
    db.close()