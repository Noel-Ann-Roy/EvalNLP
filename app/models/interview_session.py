from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    question_ids = Column(JSON, nullable=False)  # ordered list of question IDs for this session
    current_index = Column(Integer, nullable=False, default=0)
    status = Column(String, nullable=False, default="in_progress")  # in_progress | completed

    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)