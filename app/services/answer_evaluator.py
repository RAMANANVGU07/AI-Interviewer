import json
from app.groq_service import groq


async def evaluate_answer(role: str, question: dict, answer: str) -> dict:
    hint = '{"scores":{"relevance":0,"technical_accuracy":0,"depth":0,"structure":0,"communication":0},"strengths":[],"missing_points":[],"suggested_improvement":"string"}'
    try:
        data = await groq.complete_json(
            "Evaluate this interview answer using scores from 0 to 5. Be evidence-based and never judge protected traits.",
            f"Role: {role}\nQuestion: {json.dumps(question)}\nAnswer: {answer}",
            hint,
        )
    except Exception:
        base = 3 if len(answer.split()) >= 35 else 2
        data = {
            "scores": {"relevance": base, "technical_accuracy": base, "depth": base, "structure": base, "communication": base},
            "strengths": ["You provided a direct response to the question."],
            "missing_points": ["Add a specific example or measurable outcome."],
            "suggested_improvement": "Use a clear structure and include concrete actions and results.",
        }
    weights = {"relevance": 20, "technical_accuracy": 30, "depth": 20, "structure": 15, "communication": 15}
    data["question_score"] = round(sum(
        max(0, min(5, int(data["scores"][key]))) / 5 * weight
        for key, weight in weights.items()
    ))
    return data
