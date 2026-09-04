from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class ConceptRubricItem(BaseModel):
    concept: str          # short label, e.g. "collision handling" - used in feedback
    claim: str             # full factual statement - used for alignment + NLI
    weight: float


class TestCaseItem(BaseModel):
    input: str
    expected_output: str


class QuestionCreate(BaseModel):
    title: str
    question_type: str  # "definition" | "compare" | "coding"
    prompt_text: str
    domain: str
    rubric: Optional[List[ConceptRubricItem]] = None
    test_cases: Optional[List[TestCaseItem]] = None


class QuestionOut(BaseModel):
    id: int
    title: str
    question_type: str
    prompt_text: str
    domain: str
    rubric: Optional[List[Dict[str, Any]]] = None
    test_cases: Optional[List[Dict[str, Any]]] = None

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    question_id: int
    answer_text: str


class ConceptResultOut(BaseModel):
    concept: str
    status: str  # "entailed" | "contradicted" | "omitted" | "neutral"
    matched_sentence: Optional[str] = None


class EvaluationResult(BaseModel):
    question_id: int
    score: float
    concept_results: List[ConceptResultOut]
    feedback: List[str]