from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.question import Question
from app.models.evaluation import Evaluation
from app.models.user import User
from app.schemas.question import AnswerSubmit, EvaluationResult, ConceptResultOut
from app.nlp.scoring import score_answer
from app.nlp.scoring_compare import score_compare_answer

router = APIRouter(prefix="/evaluate", tags=["evaluate"])


@router.post("/", response_model=EvaluationResult)
def evaluate_answer(
    payload: AnswerSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if not question.rubric:
        raise HTTPException(status_code=400, detail="This question has no rubric defined.")

    if question.question_type == "definition":
        result = score_answer(payload.answer_text, question.rubric)
    elif question.question_type == "compare":
        result = score_compare_answer(payload.answer_text, question.rubric)
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Question type '{question.question_type}' is not yet supported by /evaluate. "
                   f"Coding questions use a separate endpoint.",
        )

    # Persist this evaluation to the user's history - this is what the
    # skill graph, knowledge gap detection, and roadmap will be built from.
    evaluation_record = Evaluation(
        user_id=current_user.id,
        question_id=question.id,
        score=result["score"],
        domain=question.domain,
        concept_results=[
            {"concept": c["concept"], "status": c["status"]} for c in result["concept_results"]
        ],
        answer_text=payload.answer_text,
    )
    db.add(evaluation_record)
    db.commit()

    concept_results = [
        ConceptResultOut(
            concept=c["concept"],
            status=c["status"],
            matched_sentence=c["matched_sentence"],
        )
        for c in result["concept_results"]
    ]

    return EvaluationResult(
        question_id=question.id,
        score=result["score"],
        concept_results=concept_results,
        feedback=result["feedback"],
        per_side_scores=result.get("per_side_scores"),
        has_contrast_language=result.get("has_contrast_language"),
    )