from sqlalchemy import Column, Integer, Float, String, JSON, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=True)  # null for standalone evaluations

    score = Column(Float, nullable=False)
    domain = Column(String, nullable=False)

    concept_results = Column(JSON, nullable=True)
    answer_text = Column(String, nullable=True)
    submitted_code = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())