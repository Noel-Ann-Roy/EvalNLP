from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.roadmap import generate_roadmap

router = APIRouter(prefix="/roadmap", tags=["roadmap"])


@router.get("/")
def get_roadmap(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"user_id": current_user.id, "roadmap": generate_roadmap(current_user.id, db)}