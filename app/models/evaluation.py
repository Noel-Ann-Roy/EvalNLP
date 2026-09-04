from sqlalchemy import Column, Integer, Float, String, JSON, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)

    score = Column(Float, nullable=False)
    domain = Column(String, nullable=False)  # denormalized from Question, for fast skill-graph queries

    # Per-concept breakdown, e.g.
    # [{"concept": "collision handling", "status": "contradicted"}, ...]
    concept_results = Column(JSON, nullable=True)

    answer_text = Column(String, nullable=True)  # null for coding submissions
    submitted_code = Column(String, nullable=True)  # null for NLP-based questions

    created_at = Column(DateTime(timezone=True), server_default=func.now())