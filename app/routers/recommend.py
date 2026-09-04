from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.question import QuestionOut
from app.services.recommend import recommend_question

router = APIRouter(prefix="/recommend-question", tags=["recommend"])


@router.get("/")
def get_recommended_question(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = recommend_question(current_user.id, db)
    if not result:
        raise HTTPException(status_code=404, detail="No questions available in the system")
    return {"reason": result["reason"], "question": QuestionOut.model_validate(result["question"])}