from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.question import HeatmapResponse, StreakResponse, BadgesResponse
from app.services.activity import compute_heatmap, compute_streak, compute_badges

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("/heatmap", response_model=HeatmapResponse)
def get_heatmap(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return HeatmapResponse(heatmap=compute_heatmap(current_user.id, db))


@router.get("/streak", response_model=StreakResponse)
def get_streak(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return StreakResponse(**compute_streak(current_user.id, db))


@router.get("/badges", response_model=BadgesResponse)
def get_badges(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return BadgesResponse(badges=compute_badges(current_user.id, db))