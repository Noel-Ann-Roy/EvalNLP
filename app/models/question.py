from sqlalchemy import Column, Integer, String, Text, JSON
from app.core.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    question_type = Column(String, nullable=False)  # "definition" | "compare" | "coding" | "prompt_image"
    prompt_text = Column(Text, nullable=False)
    domain = Column(String, nullable=False)  # e.g. "DSA", "Networking", "DBMS", "Prompt Generation"

    # Rubric: list of concept dicts, e.g.
    # [{"concept": "hash collision", "weight": 0.4}, {"concept": "load factor", "weight": 0.6}]
    rubric = Column(JSON, nullable=True)

    # For coding questions only: test cases as JSON
    # [{"input": "...", "expected_output": "..."}]
    test_cases = Column(JSON, nullable=True)

    # For prompt_image questions only. Server-side settings, never returned by the API:
    # {"reference_image": "/static/prompt_images/q1_reference.png", "seed": 7, "gold_prompt": "...",
    #  "floor": 0.83, "ceiling": 0.97, "power": 2.0, "max_attempts": 3}
    config = Column(JSON, nullable=True)

    @property
    def reference_image(self):
        """Public URL of the image the student must recreate (the only config value exposed)."""
        return (self.config or {}).get("reference_image")