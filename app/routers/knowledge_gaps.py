from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.knowledge_gaps import detect_knowledge_gaps

router = APIRouter(prefix="/knowledge-gaps", tags=["knowledge-gaps"])


@router.get("/")
def get_knowledge_gaps(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"user_id": current_user.id, "gaps": detect_knowledge_gaps(current_user.id, db)}