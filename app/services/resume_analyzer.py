from app.api.schemas.resume import ResumeProfile
from app.groq_service import groq
from pydantic import ValidationError


PROFILE_LIST_FIELDS = (
    "skills",
    "education",
    "projects",
    "experience",
    "tools",
    "clarification_points",
)


def _value_as_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (str, int, float)):
        return str(value).strip()
    if isinstance(value, list):
        return "; ".join(part for item in value if (part := _value_as_text(item)))
    if isinstance(value, dict):
        return "; ".join(
            f"{key.replace('_', ' ').capitalize()}: {text}"
            for key, raw in value.items()
            if (text := _value_as_text(raw))
        )
    return ""


def _profile_from_groq(data) -> ResumeProfile:
    if not isinstance(data, dict):
        raise ValueError("Groq resume response must be a JSON object.")
    normalized = {"summary": _value_as_text(data.get("summary", ""))}
    for field in PROFILE_LIST_FIELDS:
        raw_items = data.get(field, [])
        if not isinstance(raw_items, list):
            raw_items = [raw_items]
        normalized[field] = [
            text for item in raw_items
            if (text := _value_as_text(item))
        ]
    return ResumeProfile.model_validate(normalized)


def fallback_profile(text: str) -> ResumeProfile:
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
    hint = '{"summary":"string","skills":[],"education":[],"projects":[],"experience":[],"tools":[],"clarification_points":[]}'
    try:
        data = await groq.complete_json(
            "Extract only facts present in the resume. Never invent experience or qualifications.",
            f"Target role: {role}\nResume text:\n{text[:12000]}",
            hint,
        )
        return _profile_from_groq(data)
    except RuntimeError:
        return fallback_profile(text)
    except (ValidationError, TypeError, ValueError):
        return fallback_profile(text)
