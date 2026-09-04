from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.evaluation import Evaluation
from app.models.question import Question
from app.services.mastery import get_resolved_concepts_by_evaluation, compute_effective_score


def compute_skill_graph(user_id: int, db: Session) -> list[dict]:
    """
    Returns per-domain mastery for a user. Scores account for any concepts
    later confirmed via resolved adaptive follow-ups - so correcting a
    misconception raises mastery instead of leaving a permanent low mark.
    """
    evaluations = db.query(Evaluation).filter(Evaluation.user_id == user_id).all()
    resolved_map = get_resolved_concepts_by_evaluation(user_id, db)

    domain_totals = defaultdict(lambda: {"sum": 0.0, "count": 0})

    for ev in evaluations:
        question = db.query(Question).filter(Question.id == ev.question_id).first()
        resolved = resolved_map.get(ev.id, set())
        effective_score = compute_effective_score(ev, question, resolved)

        domain_totals[ev.domain]["sum"] += effective_score
        domain_totals[ev.domain]["count"] += 1

    skill_graph = [
        {
            "domain": domain,
            "mastery_percent": round(totals["sum"] / totals["count"] * 100, 2),
            "attempt_count": totals["count"],
        }
        for domain, totals in domain_totals.items()
    ]

    skill_graph.sort(key=lambda x: x["mastery_percent"])
    return skill_graph