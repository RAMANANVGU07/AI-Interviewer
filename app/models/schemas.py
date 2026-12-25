from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator


class CandidateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    target_role: str = Field(min_length=1, max_length=150)


class ResumeProfile(BaseModel):
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    clarification_points: list[str] = Field(default_factory=list)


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


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(
        min_length=5,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=10, max_length=128)
    confirm_password: str = Field(min_length=10, max_length=128)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 2:
            raise ValueError("Full name must contain at least 2 characters.")
        return normalized

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: Any) -> Any:
        return value.strip().lower() if isinstance(value, str) else value

    @model_validator(mode="after")
    def passwords_match(self) -> "SignupRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginRequest(BaseModel):
    email: str = Field(
        min_length=5,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(min_length=1, max_length=128)
    remember_me: bool = False

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: Any) -> Any:
        return value.strip().lower() if isinstance(value, str) else value
