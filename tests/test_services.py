import pytest
from app.api.schemas.resume import ResumeProfile
from app.services.question_generator import generate_questions
from app.services.answer_evaluator import evaluate_answer
from app.services.resume_analyzer import _profile_from_groq


@pytest.mark.asyncio
async def test_question_generation_has_configured_count():
    profile = ResumeProfile(skills=["Python"], projects=["Data dashboard"])
    questions = await generate_questions("Python Developer", profile, 5, [])
    assert len(questions) == 5
    assert questions[0]["id"] == "q_001"


@pytest.mark.asyncio
async def test_answer_evaluation_returns_score():
    question = {"id": "q_001", "question": "Explain Python.", "category": "technical"}
    feedback = await evaluate_answer("Python Developer", question, "Python is a general-purpose language. I use it to build APIs.")
    assert 0 <= feedback["question_score"] <= 100
    assert set(feedback["scores"]) == {"relevance", "technical_accuracy", "depth", "structure", "communication"}


def test_resume_profile_accepts_structured_education_projects_and_experience():
    profile = _profile_from_groq({
        "summary": "Engineering student",
        "skills": ["Python"],
        "education": [{"degree": "B.Tech", "field": "Electronics", "details": "CGPA: 7.34"}],
        "projects": [{"name": "Mini Database Engine", "description": "Built a query engine."}],
        "experience": [{"role": "Embedded Systems Intern", "company": "Example Co."}],
    })

    assert profile.education == ["Degree: B.Tech; Field: Electronics; Details: CGPA: 7.34"]
    assert profile.projects == ["Name: Mini Database Engine; Description: Built a query engine."]
    assert profile.experience == ["Role: Embedded Systems Intern; Company: Example Co."]
