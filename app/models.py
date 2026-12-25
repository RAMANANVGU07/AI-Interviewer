"""Legacy schema module; canonical schemas live in the app.models package."""

from app.models.schemas import (
    AnswerCreate,
    CandidateCreate,
    InterviewCreate,
    LoginRequest,
    ResumeProfile,
    SignupRequest,
)

__all__ = [
    "AnswerCreate",
    "CandidateCreate",
    "InterviewCreate",
    "LoginRequest",
    "ResumeProfile",
    "SignupRequest",
]

