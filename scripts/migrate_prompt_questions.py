"""
One-time, safe to re-run: adds the questions.config column and the prompt_attempts table.
Usage (venv active, from D:\\evalnlp):  python -m scripts.migrate_prompt_questions
"""
from sqlalchemy import inspect, text

from app.core.database import Base, engine
from app.models import user, question, evaluation, follow_up, interview_session, prompt_attempt  # noqa: F401

cols = [c["name"] for c in inspect(engine).get_columns("questions")]
if "config" not in cols:
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE questions ADD COLUMN config JSON"))
    print("Added questions.config column.")
else:
    print("questions.config already exists.")

Base.metadata.create_all(bind=engine)  # creates prompt_attempts if missing
print("Tables ready:", sorted(inspect(engine).get_table_names()))