from sqlalchemy.orm import Session

from app.services.knowledge_gaps import detect_knowledge_gaps
from app.services.resources import get_resources_for_domain

CONCEPTS_PER_WEEK = 2


def generate_roadmap(user_id: int, db: Session) -> list[dict]:
    """
    Turns detected knowledge gaps into a week-by-week study plan.
    Gaps are already sorted by severity (contradictions weighted higher than
    omissions), so the roadmap tackles the most severe misconceptions first.
    """
    gaps = detect_knowledge_gaps(user_id, db)

    if not gaps:
        return []

    weeks = []
    for i in range(0, len(gaps), CONCEPTS_PER_WEEK):
        week_gaps = gaps[i : i + CONCEPTS_PER_WEEK]
        week_number = (i // CONCEPTS_PER_WEEK) + 1

        focus_items = []
        for gap in week_gaps:
            focus_items.append({
                "concept": gap["concept"],
                "domain": gap["domain"],
                "reason": (
                    "Previously contradicted - indicates a misconception to correct"
                    if gap["times_contradicted"] > 0
                    else "Previously omitted - not yet covered in your answers"
                ),
                "resources": get_resources_for_domain(gap["domain"]),
            })

        weeks.append({
            "week": week_number,
            "focus_concepts": focus_items,
        })

    return weeks