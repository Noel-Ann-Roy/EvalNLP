from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.evaluation import Evaluation


def compute_skill_graph(user_id: int, db: Session) -> list[dict]:
    """
    Returns per-domain mastery for a user, based on their evaluation history.
    mastery_percent = average score across all evaluations in that domain * 100.
    """
    rows = (
        db.query(
            Evaluation.domain,
            func.avg(Evaluation.score).label("avg_score"),
            func.count(Evaluation.id).label("attempt_count"),
        )
        .filter(Evaluation.user_id == user_id)
        .group_by(Evaluation.domain)
        .all()
    )

    skill_graph = [
        {
            "domain": row.domain,
            "mastery_percent": round(row.avg_score * 100, 2),
            "attempt_count": row.attempt_count,
        }
        for row in rows
    ]

    # Sort by mastery ascending - weakest domains first, most useful ordering
    # for a learner scanning where to focus.
    skill_graph.sort(key=lambda x: x["mastery_percent"])

    return skill_graph