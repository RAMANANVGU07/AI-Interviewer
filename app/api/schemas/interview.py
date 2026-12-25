from pydantic import BaseModel, Field


class InterviewCreate(BaseModel):
    candidate_id: str
    resume_id: str
    mode: str = "text"
    question_count: int = Field(default=5, ge=1, le=10)
    categories: list[str] = Field(default_factory=list)


class AnswerCreate(BaseModel):
    question_id: str
    answer: str = Field(min_length=1, max_length=5000)
    mode: str = "text"
