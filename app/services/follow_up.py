from sqlalchemy.orm import Session

from app.models.evaluation import Evaluation
from app.models.question import Question
from app.models.follow_up import FollowUpAttempt
from app.nlp.verification import verify_claim


def get_available_follow_ups(evaluation_id: int, user_id: int, db: Session) -> list[dict]:
    """
    Returns follow-up questions for concepts that were missed (contradicted/omitted)
    in a specific past evaluation, where the question's rubric defines a follow_up_prompt
    for that concept.
    """
    evaluation = (
        db.query(Evaluation)
        .filter(Evaluation.id == evaluation_id, Evaluation.user_id == user_id)
        .first()
    )
    if not evaluation or not evaluation.concept_results:
        return []

    question = db.query(Question).filter(Question.id == evaluation.question_id).first()
    if not question or not question.rubric:
        return []

    rubric_by_concept = {item["concept"]: item for item in question.rubric}

    follow_ups = []
    for concept_result in evaluation.concept_results:
        if concept_result.get("status") not in ("contradicted", "omitted"):
            continue

        concept_name = concept_result.get("concept")
        rubric_item = rubric_by_concept.get(concept_name)
        if not rubric_item or not rubric_item.get("follow_up_prompt"):
            continue

        follow_ups.append({
            "concept": concept_name,
            "domain": evaluation.domain,
            "follow_up_prompt": rubric_item["follow_up_prompt"],
            "claim": rubric_item["claim"],  # needed internally when they answer
        })

    return follow_ups


def resolve_follow_up(
    user_id: int,
    evaluation_id: int,
    concept: str,
    answer_text: str,
    db: Session,
) -> dict:
    """
    Verifies a candidate's answer to a follow-up question against the concept's
    original rubric claim. If entailed, marks the concept as resolved - this is
    what allows a "missed" concept to flip to "confirmed" in mastery history.
    """
    evaluation = (
        db.query(Evaluation)
        .filter(Evaluation.id == evaluation_id, Evaluation.user_id == user_id)
        .first()
    )
    if not evaluation:
        raise ValueError("Evaluation not found")

    question = db.query(Question).filter(Question.id == evaluation.question_id).first()
    rubric_item = next((item for item in question.rubric if item["concept"] == concept), None)
    if not rubric_item:
        raise ValueError("Concept not found in this question's rubric")

    nli_result = verify_claim(premise=answer_text, hypothesis=rubric_item["claim"])
    resolved = nli_result["label"] == "entailment"

    attempt = FollowUpAttempt(
        user_id=user_id,
        evaluation_id=evaluation_id,
        concept=concept,
        domain=evaluation.domain,
        follow_up_prompt=rubric_item.get("follow_up_prompt", ""),
        answer_text=answer_text,
        resolved=resolved,
        nli_label=nli_result["label"],
    )
    db.add(attempt)
    db.commit()

    return {
        "concept": concept,
        "resolved": resolved,
        "nli_label": nli_result["label"],
        "scores": nli_result["scores"],
    }