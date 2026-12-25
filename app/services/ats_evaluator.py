import re

from app.api.schemas.resume import ResumeProfile


_ROLE_STOP_WORDS = {
    "a",
    "an",
    "and",
    "for",
    "in",
    "junior",
    "lead",
    "of",
    "principal",
    "senior",
    "the",
    "to",
}
_SECTION_PATTERNS = {
    "Skills": re.compile(r"\b(?:technical\s+)?skills\b", re.IGNORECASE),
    "Experience": re.compile(
        r"\b(?:work\s+)?experience\b|\bemployment\s+history\b", re.IGNORECASE
    ),
    "Education": re.compile(r"\beducation(?:al)?\b", re.IGNORECASE),
    "Projects": re.compile(r"\bprojects?\b", re.IGNORECASE),
}
_METRIC_PATTERN = re.compile(
    r"(?:\b\d+(?:[,.]\d+)?\s*(?:%|percent\b|users?\b|customers?\b|clients?\b|"
    r"projects?\b|teams?\b|hours?\b|days?\b|weeks?\b|months?\b|years?\b)|[$£€]\s*\d)",
    re.IGNORECASE,
)
_IMPACT_VERB_PATTERN = re.compile(
    r"\b(?:achieved|automated|built|delivered|grew|improved|increased|"
    r"launched|reduced|saved|streamlined)\b",
    re.IGNORECASE,
)


def _role_keywords(role: str) -> list[str]:
    words = re.findall(r"[a-z0-9+#.]+", role.lower())
    return list(dict.fromkeys(word for word in words if word not in _ROLE_STOP_WORDS))


def evaluate_resume_ats(
    text: str, role: str, profile: ResumeProfile
) -> dict[str, object]:
    """Return a transparent, rule-based estimate of resume match for a target role."""
    normalized_text = text.lower()

    keywords = _role_keywords(role)
    matched_keywords = [word for word in keywords if word in normalized_text]
    missing_keywords = [word for word in keywords if word not in normalized_text]
    keyword_score = round(35 * len(matched_keywords) / len(keywords)) if keywords else 0

    profile_skills = list(dict.fromkeys(profile.skills + profile.tools))
    matched_skills = [
        skill for skill in profile_skills if skill.lower() in normalized_text
    ]
    skills_score = min(len(matched_skills), 5) * 4

    found_sections = [
        name for name, pattern in _SECTION_PATTERNS.items() if pattern.search(text)
    ]
    sections_score = len(found_sections) * 5

    metric_count = len(_METRIC_PATTERN.findall(text))
    impact_verb_count = len(_IMPACT_VERB_PATTERN.findall(text))
    impact_score = min(25, metric_count * 8 + min(impact_verb_count, 3) * 3)

    improvements = []
    if missing_keywords:
        terms = ", ".join(missing_keywords[:5])
        improvements.append(
            f"If accurate for your background, include relevant target-role terms such as {terms}."
        )
    if len(matched_skills) < 3:
        improvements.append(
            "Add a clearly labeled Skills section with specific tools and skills relevant to the role."
        )
    missing_sections = [
        name for name in _SECTION_PATTERNS if name not in found_sections
    ]
    if missing_sections:
        improvements.append(
            f"Add clearly labeled section(s): {', '.join(missing_sections)}."
        )
    if metric_count < 2:
        improvements.append(
            "Strengthen experience and project bullets with measurable outcomes, such as time saved, users reached, or performance improved."
        )
    if impact_verb_count == 0:
        improvements.append(
            "Start achievement bullets with clear action verbs that describe your contribution."
        )

    breakdown = [
        {
            "label": "Target-role keyword match",
            "score": keyword_score,
            "max_score": 35,
        },
        {"label": "Relevant listed skills", "score": skills_score, "max_score": 20},
        {"label": "Resume sections", "score": sections_score, "max_score": 20},
        {"label": "Measurable impact", "score": impact_score, "max_score": 25},
    ]

    return {
        "score": keyword_score + skills_score + sections_score + impact_score,
        "breakdown": breakdown,
        "improvements": improvements,
        "disclaimer": (
            "Estimated resume-to-role match based on extracted text; actual ATS "
            "systems and employer criteria vary."
        ),
    }
