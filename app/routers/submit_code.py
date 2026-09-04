from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.question import Question
from app.models.evaluation import Evaluation
from app.models.user import User
from app.schemas.question import CodeSubmit, CodeEvaluationResult, TestCaseResult
from app.sandbox.executor import run_code_against_tests

router = APIRouter(prefix="/submit-code", tags=["submit-code"])


@router.post("/", response_model=CodeEvaluationResult)
def submit_code(
    payload: CodeSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = db.query(Question).filter(Question.id == payload.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if question.question_type != "coding":
        raise HTTPException(
            status_code=400,
            detail=f"Question type '{question.question_type}' is not a coding question. "
                   f"Use /evaluate/ instead.",
        )

    if not question.test_cases:
        raise HTTPException(status_code=400, detail="This question has no test cases defined.")

    result = run_code_against_tests(payload.code, question.test_cases)

    evaluation_record = Evaluation(
        user_id=current_user.id,
        question_id=question.id,
        score=result["score"],
        domain=question.domain,
        concept_results=None,  # not applicable for coding questions
        submitted_code=payload.code,
    )
    db.add(evaluation_record)
    db.commit()

    return CodeEvaluationResult(
        question_id=question.id,
        score=result["score"],
        passed=result["passed"],
        total=result["total"],
        results=[TestCaseResult(**r) for r in result["results"]],
    )