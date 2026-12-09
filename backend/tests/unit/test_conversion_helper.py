from datetime import timedelta

import pytest

from app.helper.conversion_helper import to_interview_session_data
from app.model.enums import Difficulty, InterviewRound, SessionStatus
from app.pojo.company_pojo import CompanyPojo
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.util.time_util import utc_now


def in_progress_session(time_left: timedelta) -> InterviewSessionPojo:
    now = utc_now()
    return InterviewSessionPojo(
        id=1,
        candidate_id=1,
        company_id=1,
        role_id=1,
        round=InterviewRound.TECHNICAL,
        difficulty=Difficulty.EASY,
        duration_minutes=15,
        max_questions=5,
        total_questions=5,
        answered_count=0,
        skipped_count=0,
        status=SessionStatus.IN_PROGRESS,
        created_at=now,
        started_at=now,
        expires_at=now + time_left,
    )


@pytest.mark.parametrize(
    ("time_left", "remaining_seconds"),
    [(timedelta(milliseconds=400), 1), (timedelta(seconds=-1), 0)],
)
def test_remaining_seconds_reach_zero_only_when_time_is_up(time_left, remaining_seconds):
    session = in_progress_session(time_left)

    data = to_interview_session_data(session, CompanyPojo(name="Amazon"), JobRolePojo(title="SDE-1"))

    assert data.remaining_seconds == remaining_seconds
