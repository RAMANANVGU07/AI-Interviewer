import pytest
from app.services.answer_evaluator import evaluate_answer


@pytest.mark.asyncio
async def test_weighted_answer_score_is_bounded():
    question = {"id": "q_001", "category": "technical", "question": "Explain a technical approach."}
    feedback = await evaluate_answer("Software Engineer", question, "I identified the problem, built a tested Python API, and measured latency.")
    assert 0 <= feedback["question_score"] <= 100
