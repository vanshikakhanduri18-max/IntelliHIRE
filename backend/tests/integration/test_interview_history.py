from datetime import timedelta
from http import HTTPStatus

from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.util.time_util import utc_now

OTHER_CANDIDATE_EMAIL = "other.candidate@example.com"


def create_sessions(interview_client, session_form: dict, count: int) -> list[int]:
    return [interview_client.create_session(session_form).json()["id"] for _ in range(count)]


def test_history_lists_only_the_candidates_own_sessions_newest_first(interview_client, session_form):
    own_session_ids = create_sessions(interview_client, session_form, count=2)
    create_sessions(interview_client.as_candidate(OTHER_CANDIDATE_EMAIL), session_form, count=1)

    history = interview_client.get_history().json()

    assert [session["id"] for session in history] == list(reversed(own_session_ids))
    assert {(session["company_name"], session["role_title"]) for session in history} == {("Amazon", "SDE-1")}


def test_history_is_paged(interview_client, session_form):
    session_ids = create_sessions(interview_client, session_form, count=3)

    first_page = interview_client.get_history(page_number=1, page_size=2).json()
    second_page = interview_client.get_history(page_number=2, page_size=2).json()

    assert [session["id"] for session in first_page] == [session_ids[2], session_ids[1]]
    assert [session["id"] for session in second_page] == [session_ids[0]]


def test_history_shows_sessions_whose_time_is_up_as_expired(interview_client, session_form, session_factory):
    session = interview_client.create_started_session(session_form)
    with session_factory.begin() as db_session:
        db_session.get(InterviewSessionPojo, session["id"]).expires_at = utc_now() - timedelta(seconds=1)

    history = interview_client.get_history().json()

    assert history[0]["status"] == "EXPIRED"


def test_history_rejects_a_page_size_above_the_limit(interview_client):
    response = interview_client.get_history(page_size=101)

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
