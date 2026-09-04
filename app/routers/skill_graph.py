from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.skill_graph import compute_skill_graph

router = APIRouter(prefix="/skill-graph", tags=["skill-graph"])


@router.get("/")
def get_skill_graph(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return {"user_id": current_user.id, "skill_graph": compute_skill_graph(current_user.id, db)}