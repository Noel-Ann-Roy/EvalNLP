from sqlalchemy import Column, Integer, String, Text, JSON
from app.core.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    question_type = Column(String, nullable=False)  # "definition" | "compare" | "coding"
    prompt_text = Column(Text, nullable=False)
    domain = Column(String, nullable=False)  # e.g. "DSA", "Networking", "DBMS"

    # Rubric: list of concept dicts, e.g.
    # [{"concept": "hash collision", "weight": 0.4}, {"concept": "load factor", "weight": 0.6}]
    rubric = Column(JSON, nullable=True)

    # For coding questions only: test cases as JSON
    # [{"input": "...", "expected_output": "..."}]
    test_cases = Column(JSON, nullable=True)