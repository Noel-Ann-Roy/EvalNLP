from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class ConceptRubricItem(BaseModel):
    concept: str
    claim: str
    weight: float
    side: Optional[str] = None  # "A" | "B" - only used for compare/contrast questions
    follow_up_prompt: Optional[str] = None  # asked when this concept is missed/contradicted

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
    per_side_scores: Optional[Dict[str, float]] = None
    has_contrast_language: Optional[bool] = None

class CodeSubmit(BaseModel):
    question_id: int
    code: str


class TestCaseResult(BaseModel):
    test_case_index: int
    status: str
    expected_output: str
    actual_output: str
    stderr: Optional[str] = None


class CodeEvaluationResult(BaseModel):
    question_id: int
    score: float
    passed: int
    total: int
    results: List[TestCaseResult]

class FollowUpAnswerSubmit(BaseModel):
    evaluation_id: int
    concept: str
    answer_text: str

class EvaluationHistoryItem(BaseModel):
    evaluation_id: int
    question_id: int
    question_title: str
    question_type: str
    domain: str
    score: float
    created_at: str