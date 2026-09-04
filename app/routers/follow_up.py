from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.question import FollowUpAnswerSubmit
from app.services.follow_up import get_available_follow_ups, resolve_follow_up

router = APIRouter(prefix="/follow-up", tags=["follow-up"])


@router.get("/{evaluation_id}")
def list_follow_ups(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {"follow_ups": get_available_follow_ups(evaluation_id, current_user.id, db)}


@router.post("/answer")
def answer_follow_up(
    payload: FollowUpAnswerSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        result = resolve_follow_up(
            user_id=current_user.id,
            evaluation_id=payload.evaluation_id,
            concept=payload.concept,
            answer_text=payload.answer_text,
            db=db,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return result