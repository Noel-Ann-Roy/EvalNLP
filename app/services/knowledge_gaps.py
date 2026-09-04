from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.evaluation import Evaluation
from app.services.mastery import get_resolved_concepts_by_evaluation


def detect_knowledge_gaps(user_id: int, db: Session) -> list[dict]:
    """
    Surfaces specific concepts the user has gotten wrong (contradicted) or
    missed (omitted), aggregated across their history. Concepts later
    confirmed via a resolved adaptive follow-up are excluded - they're no
    longer a gap once the candidate has demonstrated understanding.
    """
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id, Evaluation.concept_results.isnot(None))
        .all()
    )
    resolved_map = get_resolved_concepts_by_evaluation(user_id, db)

    gap_counts = defaultdict(lambda: {"contradicted": 0, "omitted": 0, "domain": None})

    for ev in evaluations:
        resolved_for_this_eval = resolved_map.get(ev.id, set())
        for concept_result in ev.concept_results or []:
            concept = concept_result.get("concept")
            if concept in resolved_for_this_eval:
                continue  # confirmed via follow-up - no longer a gap

            status = concept_result.get("status")
            if status in ("contradicted", "omitted"):
                gap_counts[concept][status] += 1
                gap_counts[concept]["domain"] = ev.domain

    gaps = []
    for concept, counts in gap_counts.items():
        total_misses = counts["contradicted"] + counts["omitted"]
        gaps.append({
            "concept": concept,
            "domain": counts["domain"],
            "times_contradicted": counts["contradicted"],
            "times_omitted": counts["omitted"],
            "total_misses": total_misses,
            "severity_score": counts["contradicted"] * 2 + counts["omitted"],
        })

    gaps.sort(key=lambda g: g["severity_score"], reverse=True)
    return gaps