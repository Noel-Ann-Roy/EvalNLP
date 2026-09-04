from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.evaluation import Evaluation


def detect_knowledge_gaps(user_id: int, db: Session) -> list[dict]:
    """
    Scans a user's evaluation history and surfaces specific concepts they've
    gotten wrong (contradicted) or missed (omitted), not just a domain percentage.
    Concepts are aggregated across all attempts - a concept that recurs as a
    gap across multiple questions is a stronger signal than a single miss.
    """
    evaluations = (
        db.query(Evaluation)
        .filter(Evaluation.user_id == user_id, Evaluation.concept_results.isnot(None))
        .all()
    )

    gap_counts = defaultdict(lambda: {"contradicted": 0, "omitted": 0, "domain": None})

    for ev in evaluations:
        for concept_result in ev.concept_results or []:
            status = concept_result.get("status")
            concept = concept_result.get("concept")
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
            # Contradictions indicate a misconception (worse) vs. omission (just unknown) -
            # weight them higher when ranking severity, consistent with the project's
            # core design principle that contradictions matter more than omissions.
            "severity_score": counts["contradicted"] * 2 + counts["omitted"],
        })

    gaps.sort(key=lambda g: g["severity_score"], reverse=True)
    return gaps