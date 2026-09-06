from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.evaluation import Evaluation
from app.models.question import Question
from app.schemas.question import EvaluationHistoryItem, EvaluationDetail

router = APIRouter(prefix="/history", tags=["history"])


@router.get("/", response_model=list[EvaluationHistoryItem])
def get_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = (
        db.query(Evaluation, Question.title, Question.question_type)
        .join(Question, Evaluation.question_id == Question.id)
        .filter(Evaluation.user_id == current_user.id)
        .order_by(Evaluation.created_at.desc())
        .all()
    )

    return [
        EvaluationHistoryItem(
            evaluation_id=ev.id,
            question_id=ev.question_id,
            question_title=title,
            question_type=qtype,
            domain=ev.domain,
            score=ev.score,
            created_at=ev.created_at.isoformat() if ev.created_at else "",
        )
        for ev, title, qtype in rows
    ]


@router.get("/{evaluation_id}", response_model=EvaluationDetail)
def get_history_detail(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    evaluation = (
        db.query(Evaluation)
        .filter(Evaluation.id == evaluation_id, Evaluation.user_id == current_user.id)
        .first()
    )
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    question = db.query(Question).filter(Question.id == evaluation.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Associated question not found")

    return EvaluationDetail(
        evaluation_id=evaluation.id,
        question_id=evaluation.question_id,
        question_title=question.title,
        question_type=question.question_type,
        domain=evaluation.domain,
        prompt_text=question.prompt_text,
        score=evaluation.score,
        created_at=evaluation.created_at.isoformat() if evaluation.created_at else "",
        answer_text=evaluation.answer_text,
        submitted_code=evaluation.submitted_code,
        concept_results=evaluation.concept_results,
    )