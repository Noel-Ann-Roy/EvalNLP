from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.question import InterviewStartRequest, InterviewAnswerSubmit, QuestionOut, FlagSubmit, InterviewReportOut
from app.services.interview import (
    start_interview, get_session, get_current_question,
    submit_interview_answer, get_interview_report, record_flag,
)

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/start")
def start(payload: InterviewStartRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        session = start_interview(
            current_user.id, payload.num_questions, payload.domain, payload.time_limit_seconds, db
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    first_question = get_current_question(session, db)
    return {
        "session_id": session.id,
        "total_questions": len(session.question_ids),
        "time_limit_seconds": session.time_limit_seconds,
        "current_question": QuestionOut.model_validate(first_question) if first_question else None,
    }


@router.get("/{session_id}/current")
def current(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        session = get_session(session_id, current_user.id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    question = get_current_question(session, db)
    return {
        "session_status": session.status,
        "current_question": QuestionOut.model_validate(question) if question else None,
    }


@router.post("/{session_id}/answer")
def answer(session_id: int, payload: InterviewAnswerSubmit, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        result = submit_interview_answer(
            session_id, current_user.id, db,
            answer_text=payload.answer_text, code=payload.code,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return result


@router.post("/{session_id}/flag")
def flag(session_id: int, payload: FlagSubmit, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return record_flag(session_id, current_user.id, payload.flag_type, db)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{session_id}/report", response_model=InterviewReportOut)
def report(session_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        return get_interview_report(session_id, current_user.id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))