from app.api.schemas.resume import ResumeProfile
from app.groq_service import groq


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
        skill_text = ", ".join(profile.skills[:3]) if profile.skills else "a relevant project"
        templates = [
            ("behavioural", f"Tell me about a situation where you demonstrated skills relevant to the {role} role."),
            ("technical", f"How would you apply {skill_text} to solve a practical problem in this role?"),
            ("project", "Walk me through a project you are proud of and explain your contribution."),
            ("technical", f"What technical concepts should a strong {role} candidate understand?"),
            ("behavioural", "Describe a challenge you faced, how you responded, and what you learned."),
        ]
        questions = []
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
