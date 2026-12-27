from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.prompt_attempt import PromptAttempt
from app.models.user import User
from app.schemas.prompt import PromptAttemptOut, PromptAttemptSubmit, PromptStateOut
from app.services import prompt_image as svc

router = APIRouter(prefix="/prompt-questions", tags=["prompt-questions"])


def _raise(exc: svc.PromptError):
    raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.get("/{question_id}/state", response_model=PromptStateOut)
def get_state(question_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        q = svc.get_prompt_question(db, question_id)
    except svc.PromptError as exc:
        _raise(exc)
    return svc.get_state(db, user.id, q)


@router.post("/{question_id}/attempts", response_model=PromptAttemptOut, status_code=202)
def create_attempt(question_id: int, body: PromptAttemptSubmit,
                   db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        q = svc.get_prompt_question(db, question_id)
        return svc.start_attempt(db, user.id, q, body.prompt_text)
    except svc.PromptError as exc:
        _raise(exc)


@router.get("/attempts/{attempt_id}", response_model=PromptAttemptOut)
def get_attempt(attempt_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.get(PromptAttempt, attempt_id)
    if a is None or a.user_id != user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
    return a