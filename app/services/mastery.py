from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.follow_up import FollowUpAttempt
from app.models.evaluation import Evaluation
from app.models.question import Question

STATUS_SCORE = {"entailed": 1.0, "contradicted": -0.5, "omitted": 0.0, "neutral": 0.0}


def get_resolved_concepts_by_evaluation(user_id: int, db: Session) -> dict[int, set[str]]:
    """Returns {evaluation_id: {resolved_concept_names}} for a user's confirmed follow-ups."""
    rows = (
        db.query(FollowUpAttempt.evaluation_id, FollowUpAttempt.concept)
        .filter(FollowUpAttempt.user_id == user_id, FollowUpAttempt.resolved.is_(True))
        .distinct()
        .all()
    )
    resolved_map: dict[int, set[str]] = defaultdict(set)
    for evaluation_id, concept in rows:
        resolved_map[evaluation_id].add(concept)
    return resolved_map


def compute_effective_score(evaluation: Evaluation, question: Question, resolved_concepts: set[str]) -> float:
    """
    Recomputes an evaluation's score, treating any concept that was later
    confirmed via a resolved follow-up as entailed - regardless of its
    original status. Falls back to the stored score for coding questions
    (no concept_results) or if rubric info is unavailable.
    """
    if not evaluation.concept_results or not question or not question.rubric:
        return evaluation.score

    rubric_by_concept = {item["concept"]: item for item in question.rubric}

    if question.question_type == "compare":
        side_totals: dict[str, dict[str, float]] = {}
        for cr in evaluation.concept_results:
            concept = cr["concept"]
            rubric_item = rubric_by_concept.get(concept)
            if not rubric_item:
                continue
            weight = rubric_item["weight"]
            side = rubric_item.get("side") or "unspecified"
            score = 1.0 if concept in resolved_concepts else STATUS_SCORE.get(cr["status"], 0.0)
            totals = side_totals.setdefault(side, {"sum": 0.0, "wt": 0.0})
            totals["sum"] += weight * score
            totals["wt"] += weight

        per_side = {
            side: max(0.0, min(1.0, t["sum"] / t["wt"])) if t["wt"] else 0.0
            for side, t in side_totals.items()
        }
        return min(per_side.values()) if per_side else evaluation.score

    total = 0.0
    for cr in evaluation.concept_results:
        concept = cr["concept"]
        rubric_item = rubric_by_concept.get(concept)
        if not rubric_item:
            continue
        weight = rubric_item["weight"]
        score = 1.0 if concept in resolved_concepts else STATUS_SCORE.get(cr["status"], 0.0)
        total += weight * score

    return max(0.0, min(1.0, total))