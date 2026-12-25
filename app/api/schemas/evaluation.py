from pydantic import BaseModel, Field


class AnswerScores(BaseModel):
    relevance: int = Field(ge=0, le=5)
    technical_accuracy: int = Field(ge=0, le=5)
    depth: int = Field(ge=0, le=5)
    structure: int = Field(ge=0, le=5)
    communication: int = Field(ge=0, le=5)


class AnswerFeedback(BaseModel):
    scores: AnswerScores
    strengths: list[str] = Field(default_factory=list)
    missing_points: list[str] = Field(default_factory=list)
    suggested_improvement: str = ""
    question_score: int = Field(ge=0, le=100)
