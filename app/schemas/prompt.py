from typing import List, Optional
from pydantic import BaseModel, Field


class PromptAttemptSubmit(BaseModel):
    prompt_text: str = Field(min_length=3, max_length=300)


class PromptAttemptOut(BaseModel):
    id: int
    attempt_number: int
    prompt_text: str
    status: str  # "pending" | "done" | "failed"
    image_url: Optional[str] = None
    match_percent: Optional[float] = None
    error: Optional[str] = None

    class Config:
        from_attributes = True


class PromptStateOut(BaseModel):
    question_id: int
    title: str
    prompt_text: str
    reference_image: Optional[str] = None
    max_attempts: int
    attempts_used: int
    attempts_remaining: int
    best_match: Optional[float] = None
    attempts: List[PromptAttemptOut]