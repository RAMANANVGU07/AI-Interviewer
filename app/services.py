import json
from app.groq_service import groq
from app.models.schemas import ResumeProfile


def fallback_profile(text: str) -> ResumeProfile:
    words = [w.strip(".,;:()") for w in text.split()]
    skills = []
    for skill in ["Python", "JavaScript", "SQL", "React", "FastAPI", "Django", "Machine Learning", "Docker", "AWS"]:
        if skill.lower() in text.lower():
            skills.append(skill)
    return ResumeProfile(
        summary="Resume text extracted successfully. Review the profile and clarify any details.",
        skills=skills,
        clarification_points=["Confirm the candidate-approved summary and the most relevant projects."],
    )


async def analyze_resume(text: str, role: str) -> ResumeProfile:
    system = "Extract only facts present in the resume. Never invent experience or qualifications. Output strict JSON."
    hint = '{"summary":"string","skills":[],"education":[],"projects":[],"experience":[],"tools":[],"clarification_points":[]}'
    try:
        data = await groq.complete_json(
            system,
            f"Target role: {role}\nResume text:\n{text[:12000]}",
            hint,
        )
        return ResumeProfile.model_validate(data)
    except RuntimeError:
        return fallback_profile(text)


async def generate_questions(role: str, profile: ResumeProfile, count: int, categories: list[str]) -> list[dict]:
    category_text = ", ".join(categories) if categories else "behavioural, technical, project"
    hint = '{"questions":[{"id":"q_001","category":"technical","question":"string","purpose":"string","evaluation_criteria":[]}]}'
    try:
        data = await groq.complete_json(
            "Generate a role and resume-aware interview question plan. Do not claim candidate experience absent from the resume.",
            f"Role: {role}\nProfile: {profile.model_dump_json()}\nCount: {count}\nCategories: {category_text}",
            hint,
        )
        questions = data["questions"][:count]
        if len(questions) != count:
            raise RuntimeError("Incomplete question plan")
    except Exception:
        skills = profile.skills[:3]
        skill_text = ", ".join(skills) if skills else "a relevant project"
        questions = []
        templates = [
            ("behavioural", f"Tell me about a situation where you demonstrated skills relevant to the {role} role."),
            ("technical", f"How would you apply {skill_text} to solve a practical problem in this role?"),
            ("project", "Walk me through a project you are proud of and explain your contribution."),
            ("technical", f"What technical concepts should a strong {role} candidate understand?"),
            ("behavioural", "Describe a challenge you faced, how you responded, and what you learned."),
        ]
        for i in range(count):
            category, question = templates[i % len(templates)]
            questions.append({
                "id": f"q_{i + 1:03d}",
                "category": category,
                "question": question,
                "purpose": "Assess role relevance and communication",
                "evaluation_criteria": ["Relevance", "Technical accuracy", "Depth", "Structure", "Communication"],
            })
    for i, question in enumerate(questions):
        question["id"] = f"q_{i + 1:03d}"
    return questions


async def evaluate_answer(role: str, question: dict, answer: str) -> dict:
    hint = '{"scores":{"relevance":0,"technical_accuracy":0,"depth":0,"structure":0,"communication":0},"strengths":[],"missing_points":[],"suggested_improvement":"string"}'
    try:
        data = await groq.complete_json(
            "Evaluate this interview answer using scores from 0 to 5. Be evidence-based and never judge protected traits.",
            f"Role: {role}\nQuestion: {json.dumps(question)}\nAnswer: {answer}",
            hint,
        )
    except Exception:
        length = len(answer.split())
        base = 3 if length >= 35 else 2
        data = {
            "scores": {"relevance": base, "technical_accuracy": base, "depth": base, "structure": base, "communication": base},
            "strengths": ["You provided a direct response to the question."],
            "missing_points": ["Add a specific example or measurable outcome."],
            "suggested_improvement": "Use a clear structure and include concrete actions and results.",
        }
    scores = data["scores"]
    weights = {"relevance": 20, "technical_accuracy": 30, "depth": 20, "structure": 15, "communication": 15}
    percentage = sum((max(0, min(5, int(scores[k]))) / 5 * weight) for k, weight in weights.items())
    data["question_score"] = round(percentage)
    return data
