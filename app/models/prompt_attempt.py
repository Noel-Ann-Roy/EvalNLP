from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base


class PromptAttempt(Base):
    """One try at a prompt_image question. Failed tries are kept but do not count."""
    __tablename__ = "prompt_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, index=True)
    attempt_number = Column(Integer, nullable=False)
    prompt_text = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="pending")  # "pending" | "done" | "failed"
    image_url = Column(String, nullable=True)
    match_percent = Column(Float, nullable=True)
    error = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())