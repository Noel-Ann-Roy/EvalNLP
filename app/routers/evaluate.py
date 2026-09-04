from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.question import Question
from app.schemas.question import AnswerSubmit, EvaluationResult, ConceptResultOut
from app.nlp.scoring import score_answer

router = APIRouter(prefix="/evaluate", tags=["evaluate"])


@router.post("/", response_model=EvaluationResult)
def evaluate_answer(payload: AnswerSubmit, db: Session = Depends(get_db)):
    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if question.question_type not in ("definition", "compare"):
        raise HTTPException(
            status_code=400,
            detail=f"Question type '{question.question_type}' is not yet supported by /evaluate. "
                   f"Coding questions use a separate endpoint.",
        )

    if not question.rubric:
        raise HTTPException(status_code=400, detail="This question has no rubric defined.")

    result = score_answer(payload.answer_text, question.rubric)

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
    )