from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator, model_validator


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
    question_type: str 
    prompt_text: str
    domain: str
    rubric: Optional[List[ConceptRubricItem]] = None
    test_cases: Optional[List[TestCaseItem]] = None

    @field_validator("question_type")
    @classmethod
    def validate_question_type(cls, v):
        allowed = {"definition", "compare", "coding", "prompt_image"}
        if v not in allowed:
            raise ValueError(f"question_type must be one of {sorted(allowed)}, got '{v}'")
        return v

    @model_validator(mode="after")
    def validate_rubric_or_test_cases_present(self):
        if self.question_type in ("definition", "compare"):
            if not self.rubric:
                raise ValueError(f"'{self.question_type}' questions require a non-empty rubric")
            if self.question_type == "compare":
                sides = {item.side for item in self.rubric}
                if len(sides) < 2 or None in sides:
                    raise ValueError("'compare' questions require rubric items with at least two distinct 'side' values")
        if self.question_type == "coding":
            if not self.test_cases:
                raise ValueError("'coding' questions require at least one test case")
        return self


class QuestionOut(BaseModel):
    id: int
    title: str
    question_type: str
    prompt_text: str
    domain: str
    rubric: Optional[List[Dict[str, Any]]] = None
    test_cases: Optional[List[Dict[str, Any]]] = None
    reference_image: Optional[str] = None

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    question_id: int
    answer_text: str = Field(min_length=1, description="Must not be empty or whitespace-only")

    @field_validator("answer_text")
    @classmethod
    def validate_not_blank(cls, v):
        if not v.strip():
            raise ValueError("answer_text cannot be empty or whitespace-only")
        return v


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
    code: str = Field(min_length=1, description="Must not be empty or whitespace-only")

    @field_validator("code")
    @classmethod
    def validate_not_blank(cls, v):
        if not v.strip():
            raise ValueError("code cannot be empty or whitespace-only")
        return v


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

class InterviewStartRequest(BaseModel):
    num_questions: int = Field(default=5, ge=1, le=20)
    domain: Optional[str] = None
    time_limit_seconds: Optional[int] = Field(default=None, ge=10, le=3600)


class InterviewAnswerSubmit(BaseModel):
    answer_text: Optional[str] = None
    code: Optional[str] = None

class EvaluationDetail(BaseModel):
    evaluation_id: int
    question_id: int
    question_title: str
    question_type: str
    domain: str
    prompt_text: str
    score: float
    created_at: str
    answer_text: Optional[str] = None
    submitted_code: Optional[str] = None
    concept_results: Optional[List[Dict[str, Any]]] = None

class HeatmapResponse(BaseModel):
    heatmap: Dict[str, int]


class StreakResponse(BaseModel):
    current_streak: int
    max_streak: int
    total_active_days: int


class BadgeItem(BaseModel):
    id: str
    name: str
    description: str
    earned: bool


class BadgesResponse(BaseModel):
    badges: List[BadgeItem]

class FlagSubmit(BaseModel):
    flag_type: str


class QuestionResultItem(BaseModel):
    question_title: str
    question_type: str
    domain: str
    score: float


class InterviewReportOut(BaseModel):
    session_id: int
    status: str
    questions_attempted: int
    average_score: float
    domain_breakdown: Dict[str, float]
    weak_concepts: List[str]
    duration_seconds: Optional[float] = None
    question_results: List[QuestionResultItem]
    flag_counts: Dict[str, int]
    total_flags: int