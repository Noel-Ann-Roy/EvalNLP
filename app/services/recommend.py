import random
from sqlalchemy.orm import Session

from app.models.question import Question
from app.models.evaluation import Evaluation
from app.services.skill_graph import compute_skill_graph


def recommend_question(user_id: int, db: Session) -> dict | None:
    """
    Recommends a question from the user's weakest domain (per skill graph),
    excluding questions they've already scored highly on. Falls back to any
    unmastered question, then to any question at all, if narrower pools are empty.
    """
    skill_graph = compute_skill_graph(user_id, db)
    weakest_domain = skill_graph[0]["domain"] if skill_graph else None

    mastered_ids = {
        ev.question_id for ev in
        db.query(Evaluation).filter(Evaluation.user_id == user_id, Evaluation.score >= 0.9).all()
    }

    query = db.query(Question).filter(Question.question_type != "prompt_image")
    if weakest_domain:
        query = query.filter(Question.domain == weakest_domain)

    candidates = [q for q in query.all() if q.id not in mastered_ids]

    reason = f"Your weakest domain is {weakest_domain}" if weakest_domain else "No history yet - starter question"

    if not candidates:
        candidates = query.all()
        reason = f"You've mastered all attempted questions in {weakest_domain} - reviewing again" if weakest_domain else reason

    if not candidates:
        candidates = db.query(Question).filter(Question.question_type != "prompt_image").all()
        reason = "No questions available in your weakest domain - showing a general question"

    if not candidates:
        return None

    question = random.choice(candidates)
    return {"question": question, "reason": reason}