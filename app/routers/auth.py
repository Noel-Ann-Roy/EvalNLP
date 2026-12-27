from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.evaluation import Evaluation
from app.models.follow_up import FollowUpAttempt
from app.models.interview_session import InterviewSession
from app.models.prompt_attempt import PromptAttempt
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    UserRegister, UserLogin, UserOut, Token,
    ChangePasswordRequest, ChangeEmailRequest, UpdateProfileRequest, DeleteAccountRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    access_token = create_access_token(subject=user.email)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserOut)
def update_profile(
    payload: UpdateProfileRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in ("work_experience", "education") and value is not None:
            value = [item if isinstance(item, dict) else item.model_dump() for item in value]
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"detail": "Password updated successfully"}


@router.post("/change-email", response_model=UserOut)
def change_email(
    payload: ChangeEmailRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    existing = db.query(User).filter(User.email == payload.new_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already in use")

    current_user.email = payload.new_email
    db.commit()
    db.refresh(current_user)
    return current_user


@router.delete("/me")
def delete_account(
    payload: DeleteAccountRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    db.query(FollowUpAttempt).filter(FollowUpAttempt.user_id == current_user.id).delete()
    db.query(Evaluation).filter(Evaluation.user_id == current_user.id).delete()
    db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).delete()
    db.query(PromptAttempt).filter(PromptAttempt.user_id == current_user.id).delete()
    db.delete(current_user)
    db.commit()
    return {"detail": "Account deleted"}

@router.get("/stats")
def get_my_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    evaluations = db.query(Evaluation).filter(Evaluation.user_id == current_user.id).all()

    total_attempts = len(evaluations)
    average_score = round(sum(ev.score for ev in evaluations) / total_attempts, 4) if total_attempts else 0.0
    domains_attempted = len({ev.domain for ev in evaluations})

    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "member_since": current_user.created_at.isoformat() if current_user.created_at else None,
        "total_questions_attempted": total_attempts,
        "average_score": average_score,
        "domains_attempted": domains_attempted,
    }