from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func

from app.core.database import Base


class FollowUpAttempt(Base):
    __tablename__ = "follow_up_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id"), nullable=False)  # original evaluation that triggered this
    concept = Column(String, nullable=False)
    domain = Column(String, nullable=False)

    follow_up_prompt = Column(String, nullable=False)
    answer_text = Column(String, nullable=False)

    resolved = Column(Boolean, nullable=False)  # True if this follow-up confirmed the concept (entailment)
    nli_label = Column(String, nullable=False)  # entailment | contradiction | neutral

    created_at = Column(DateTime(timezone=True), server_default=func.now())