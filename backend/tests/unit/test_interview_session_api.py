from datetime import timedelta
from unittest.mock import Mock

import pytest

from app.api.interview_session_api import InterviewSessionApi
from app.dao.interview_session_dao import InterviewSessionDao
from app.exception.api_exception import ApiException
from app.exception.interview_error_code import InterviewErrorCode
from app.model.enums import Difficulty, InterviewRound, QuestionStatus, SessionStatus
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.util.time_util import utc_now

SESSION_ID = 1
CANDIDATE_ID = 7


def build_session(**overrides: object) -> InterviewSessionPojo:
    fields = {
        "id": SESSION_ID,
        "candidate_id": CANDIDATE_ID,
        "company_id": 1,
        "role_id": 1,
        "round": InterviewRound.TECHNICAL,
        "difficulty": Difficulty.EASY,
        "duration_minutes": 15,
        "max_questions": 3,
        "total_questions": 3,
        "answered_count": 0,
        "skipped_count": 0,
        "status": SessionStatus.CREATED,
        "created_at": utc_now(),
    }
    return InterviewSessionPojo(**(fields | overrides))


def build_in_progress_session(**overrides: object) -> InterviewSessionPojo:
    started_at = utc_now()
    fields = {
        "status": SessionStatus.IN_PROGRESS,
        "started_at": started_at,
        "expires_at": started_at + timedelta(minutes=15),
    }
    return build_session(**(fields | overrides))


@pytest.fixture
def interview_session_dao() -> Mock:
    return Mock(spec=InterviewSessionDao)


@pytest.fixture
def interview_session_api(interview_session_dao: Mock) -> InterviewSessionApi:
    return InterviewSessionApi(interview_session_dao)


def stored_session(interview_session_dao: Mock, session: InterviewSessionPojo) -> InterviewSessionPojo:
    interview_session_dao.select_by_id_and_candidate_id.return_value = session
    return session


def assert_raises_error(error_code: InterviewErrorCode, action, *args: object) -> ApiException:
    with pytest.raises(ApiException) as raised:
        action(*args)
    assert raised.value.error_code == error_code
    return raised.value


def test_create_sets_initial_state_and_inserts_session(interview_session_api, interview_session_dao):
    interview_session_dao.insert.side_effect = lambda session: session
    session = InterviewSessionPojo(candidate_id=CANDIDATE_ID, duration_minutes=15, max_questions=5)

    created = interview_session_api.create(session, total_questions=4)

    assert created.status == SessionStatus.CREATED
    assert (created.total_questions, created.answered_count, created.skipped_count) == (4, 0, 0)
    assert created.created_at is not None
    interview_session_dao.insert.assert_called_once_with(session)


def test_get_check_raises_when_session_does_not_belong_to_candidate(interview_session_api, interview_session_dao):
    interview_session_dao.select_by_id_and_candidate_id.return_value = None

    assert_raises_error(InterviewErrorCode.SESSION_NOT_FOUND, interview_session_api.get_check, SESSION_ID, CANDIDATE_ID)
    interview_session_dao.select_by_id_and_candidate_id.assert_called_once_with(SESSION_ID, CANDIDATE_ID)


def test_get_check_keeps_session_in_progress_before_deadline(interview_session_api, interview_session_dao):
    session = stored_session(interview_session_dao, build_in_progress_session())

    assert interview_session_api.get_check(SESSION_ID, CANDIDATE_ID).status == SessionStatus.IN_PROGRESS
    assert session.ended_at is None


def test_get_check_expires_session_whose_time_is_up(interview_session_api, interview_session_dao):
    deadline = utc_now() - timedelta(seconds=1)
    session = stored_session(interview_session_dao, build_in_progress_session(expires_at=deadline))

    interview_session_api.get_check(SESSION_ID, CANDIDATE_ID)

    assert session.status == SessionStatus.EXPIRED
    assert session.ended_at == deadline


def test_start_begins_timer_for_chosen_duration(interview_session_api, interview_session_dao):
    session = stored_session(interview_session_dao, build_session(duration_minutes=30))

    interview_session_api.start(SESSION_ID, CANDIDATE_ID)

    assert session.status == SessionStatus.IN_PROGRESS
    assert session.expires_at - session.started_at == timedelta(minutes=30)


@pytest.mark.parametrize("status", [SessionStatus.IN_PROGRESS, SessionStatus.COMPLETED, SessionStatus.EXPIRED])
def test_start_rejects_session_that_is_not_created(interview_session_api, interview_session_dao, status):
    stored_session(interview_session_dao, build_in_progress_session(status=status))

    error = assert_raises_error(
        InterviewErrorCode.SESSION_ALREADY_STARTED, interview_session_api.start, SESSION_ID, CANDIDATE_ID
    )
    assert status.value in error.message


@pytest.mark.parametrize("status", [SessionStatus.CREATED, SessionStatus.COMPLETED, SessionStatus.EXPIRED])
def test_get_check_in_progress_rejects_other_statuses(interview_session_api, interview_session_dao, status):
    stored_session(interview_session_dao, build_session(status=status))

    assert_raises_error(
        InterviewErrorCode.SESSION_NOT_IN_PROGRESS,
        interview_session_api.get_check_in_progress,
        SESSION_ID,
        CANDIDATE_ID,
    )


def test_get_check_in_progress_rejects_session_whose_time_is_up(interview_session_api, interview_session_dao):
    stored_session(interview_session_dao, build_in_progress_session(expires_at=utc_now() - timedelta(seconds=1)))

    error = assert_raises_error(
        InterviewErrorCode.SESSION_NOT_IN_PROGRESS,
        interview_session_api.get_check_in_progress,
        SESSION_ID,
        CANDIDATE_ID,
    )
    assert "EXPIRED" in error.message


def test_end_completes_session_early(interview_session_api, interview_session_dao):
    session = stored_session(interview_session_dao, build_in_progress_session())

    interview_session_api.end(SESSION_ID, CANDIDATE_ID)

    assert session.status == SessionStatus.COMPLETED
    assert session.ended_at is not None


def test_record_progress_counts_answered_and_skipped_questions(interview_session_api):
    session = build_in_progress_session()

    interview_session_api.record_progress(session, QuestionStatus.ANSWERED)
    interview_session_api.record_progress(session, QuestionStatus.SKIPPED)

    assert (session.answered_count, session.skipped_count) == (1, 1)
    assert session.status == SessionStatus.IN_PROGRESS


def test_record_progress_completes_session_after_last_question(interview_session_api):
    session = build_in_progress_session(total_questions=2, answered_count=1)

    interview_session_api.record_progress(session, QuestionStatus.SKIPPED)

    assert session.status == SessionStatus.COMPLETED
    assert session.ended_at is not None


def test_get_history_expires_only_sessions_whose_time_is_up(interview_session_api, interview_session_dao):
    overdue = build_in_progress_session(id=1, expires_at=utc_now() - timedelta(seconds=1))
    running = build_in_progress_session(id=2)
    interview_session_dao.select_page_by_candidate_id.return_value = [overdue, running]

    sessions = interview_session_api.get_history(CANDIDATE_ID, page_number=1, page_size=20)

    assert [session.status for session in sessions] == [SessionStatus.EXPIRED, SessionStatus.IN_PROGRESS]
    interview_session_dao.select_page_by_candidate_id.assert_called_once_with(CANDIDATE_ID, 1, 20)
