from app.integrations.beyond_presence import BeyondPresenceAdapter
from app.services.interview_manager import InterviewManager


def test_managed_agent_prompt_uses_ordered_questions():
    questions = [
        {"category": "project", "question": "Describe your project."},
        {"category": "technical", "question": "How did you test it?"},
    ]

    prompt = BeyondPresenceAdapter._agent_prompt("Python Developer", questions)

    assert "Target role: Python Developer" in prompt
    assert "1. [project] Describe your project." in prompt
    assert "2. [technical] How did you test it?" in prompt


def test_video_transcript_groups_answer_segments_by_next_question():
    questions = [
        {"question": "Tell me about your project."},
        {"question": "How did you test it?"},
    ]
    messages = [
        {"sender": "ai", "message": "Tell me about your project."},
        {"sender": "user", "message": "I built a small application."},
        {"sender": "user", "message": "It helped track interview practice."},
        {"sender": "ai", "message": "Thanks. How did you test it?"},
        {"sender": "user", "message": "I wrote unit tests."},
        {"sender": "ai", "message": "Thank you for practising."},
    ]

    answers = InterviewManager._group_video_answers(messages, questions)

    assert answers == [
        "I built a small application. It helped track interview practice.",
        "I wrote unit tests.",
    ]


def test_video_transcript_without_next_question_keeps_partial_answer():
    questions = [{"question": "Tell me about your project."}, {"question": "How did you test it?"}]
    messages = [
        {"sender": "ai", "message": "Tell me about your project."},
        {"sender": "user", "message": "I created a web app."},
    ]

    assert InterviewManager._group_video_answers(messages, questions) == ["I created a web app."]
