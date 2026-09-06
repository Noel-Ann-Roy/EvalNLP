from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    question_ids = Column(JSON, nullable=False)
    current_index = Column(Integer, nullable=False, default=0)
    status = Column(String, nullable=False, default="in_progress")

    time_limit_seconds = Column(Integer, nullable=True)
    question_started_at = Column(DateTime(timezone=True), server_default=func.now())

    proctoring_flags = Column(JSON, nullable=True)  # [{"type": "tab_switch", "at": iso_timestamp}]

    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)