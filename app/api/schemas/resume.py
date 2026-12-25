from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    clarification_points: list[str] = Field(default_factory=list)
