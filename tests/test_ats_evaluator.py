from app.api.schemas.resume import ResumeProfile
from app.services.ats_evaluator import evaluate_resume_ats


def test_ats_assessment_scores_relevant_resume_and_caps_at_100():
    text = (
        "Data Analyst\nSkills: Python, SQL, Excel, Tableau, Power BI\n"
        "Experience: Improved reporting speed by 35% and saved 12 hours weekly. "
        "Built dashboards for 500 users.\n"
        "Projects: Automated a data quality project.\n"
        "Education: BSc Statistics."
    )
    profile = ResumeProfile(
        skills=["Python", "SQL", "Excel", "Tableau"],
        tools=["Power BI"],
    )

    assessment = evaluate_resume_ats(text, "Data Analyst", profile)

    assert assessment["score"] == 100
    assert sum(part["max_score"] for part in assessment["breakdown"]) == 100
    assert assessment["improvements"] == []


def test_ats_assessment_reports_role_and_content_gaps():
    assessment = evaluate_resume_ats(
        "Short profile with no listed results.",
        "Data Analyst",
        ResumeProfile(),
    )

    assert 0 <= assessment["score"] < 100
    assert any("target-role terms" in item for item in assessment["improvements"])
    assert any("measurable outcomes" in item for item in assessment["improvements"])
