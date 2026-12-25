from app.models.session import InterviewStatus


def test_interview_state_definitions():
    assert InterviewStatus.CONFIGURED.value == "CONFIGURED"
    assert InterviewStatus.WAITING_FOR_ANSWER.value == "WAITING_FOR_ANSWER"
    assert InterviewStatus.COMPLETED.value == "COMPLETED"
    assert InterviewStatus.CANCELLED.value == "CANCELLED"
