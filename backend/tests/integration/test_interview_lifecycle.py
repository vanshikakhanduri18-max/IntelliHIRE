from datetime import datetime, timedelta
from http import HTTPStatus

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.model.enums import QuestionStatus, SessionStatus
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.session_question_pojo import SessionQuestionPojo
from app.util.time_util import utc_now

OTHER_CANDIDATE_EMAIL = "other.candidate@example.com"


def move_deadline_to_the_past(session_factory: sessionmaker[Session], session_id: int) -> None:
    with session_factory.begin() as db_session:
        db_session.get(InterviewSessionPojo, session_id).expires_at = utc_now() - timedelta(seconds=1)


def load_session_questions(session_factory: sessionmaker[Session], session_id: int) -> list[SessionQuestionPojo]:
    with session_factory() as db_session:
        statement = select(SessionQuestionPojo).where(SessionQuestionPojo.session_id == session_id)
        return list(db_session.scalars(statement.order_by(SessionQuestionPojo.position)))


def test_start_session_begins_the_timer_for_the_chosen_duration(interview_client, session_form):
    session = interview_client.create_started_session(session_form)

    started_at = datetime.fromisoformat(session["started_at"])
    expires_at = datetime.fromisoformat(session["expires_at"])
    assert session["status"] == "IN_PROGRESS"
    assert expires_at - started_at == timedelta(minutes=15)
    assert 890 <= session["remaining_seconds"] <= 900


def test_start_session_twice_is_rejected(interview_client, session_form):
    session = interview_client.create_started_session(session_form)

    response = interview_client.start_session(session["id"])

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["code"] == "SESSION_ALREADY_STARTED"


def test_current_question_is_unavailable_before_start(interview_client, session_form):
    session_id = interview_client.create_session(session_form).json()["id"]

    response = interview_client.get_current_question(session_id)

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["code"] == "SESSION_NOT_IN_PROGRESS"


def test_current_question_shows_the_first_question_with_its_text(interview_client, session_form, question_bank):
    session = interview_client.create_started_session(session_form)

    current_question = interview_client.get_current_question(session["id"]).json()

    assert (current_question["position"], current_question["total_questions"]) == (1, 3)
    assert current_question["question_id"] in question_bank.question_ids
    assert current_question["question_text"].startswith("Technical question")
    assert current_question["topic"] == "Object Oriented Design"
    assert current_question["remaining_seconds"] > 0


def test_answering_moves_to_the_next_question(interview_client, session_form):
    session = interview_client.create_started_session(session_form)
    first_question = interview_client.get_current_question(session["id"]).json()

    answered = interview_client.answer_current_question(session["id"], "Encapsulation hides internal state")
    second_question = interview_client.get_current_question(session["id"]).json()

    assert answered.json()["answered_count"] == 1
    assert second_question["position"] == 2
    assert second_question["question_id"] != first_question["question_id"]


def test_blank_answer_skips_the_question(interview_client, session_form):
    session = interview_client.create_started_session(session_form)

    progress = interview_client.answer_current_question(session["id"], "   ").json()

    assert (progress["answered_count"], progress["skipped_count"]) == (0, 1)


def test_answer_for_a_question_that_is_not_current_is_rejected(interview_client, session_form):
    session = interview_client.create_started_session(session_form)
    current_question = interview_client.get_current_question(session["id"]).json()

    response = interview_client.submit_answer(session["id"], current_question["question_id"] + 1000, "answer")

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["code"] == "QUESTION_NOT_CURRENT"
    assert interview_client.get_session(session["id"]).json()["answered_count"] == 0


def test_submitting_the_same_answer_twice_is_rejected(interview_client, session_form):
    session = interview_client.create_started_session(session_form)
    first_question = interview_client.get_current_question(session["id"]).json()
    interview_client.submit_answer(session["id"], first_question["question_id"], "first try")

    retry = interview_client.submit_answer(session["id"], first_question["question_id"], "second try")

    assert retry.status_code == HTTPStatus.CONFLICT
    assert interview_client.get_session(session["id"]).json()["answered_count"] == 1


def test_answering_the_last_question_completes_the_session_and_saves_answers(
    interview_client, session_form, session_factory
):
    session = interview_client.create_started_session(session_form)

    for answer_text in ["Use a queue", None, "Use a stack"]:
        progress = interview_client.answer_current_question(session["id"], answer_text).json()

    assert progress["status"] == "COMPLETED"
    assert (progress["answered_count"], progress["skipped_count"]) == (2, 1)
    assert progress["ended_at"] is not None
    assert progress["remaining_seconds"] is None
    stored = load_session_questions(session_factory, session["id"])
    assert [row.status for row in stored] == [QuestionStatus.ANSWERED, QuestionStatus.SKIPPED, QuestionStatus.ANSWERED]
    assert [row.answer_text for row in stored] == ["Use a queue", None, "Use a stack"]


def test_end_session_completes_it_early_and_keeps_unanswered_questions_pending(
    interview_client, session_form, session_factory
):
    session = interview_client.create_started_session(session_form)
    interview_client.answer_current_question(session["id"], "Only answer")

    ended = interview_client.end_session(session["id"]).json()

    assert ended["status"] == "COMPLETED"
    assert ended["answered_count"] == 1
    stored = load_session_questions(session_factory, session["id"])
    assert [row.status for row in stored] == [QuestionStatus.ANSWERED, QuestionStatus.PENDING, QuestionStatus.PENDING]


def test_end_session_before_start_is_rejected(interview_client, session_form):
    session_id = interview_client.create_session(session_form).json()["id"]

    response = interview_client.end_session(session_id)

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["code"] == "SESSION_NOT_IN_PROGRESS"


def test_session_whose_time_is_up_is_expired_and_rejects_answers(interview_client, session_form, session_factory):
    session = interview_client.create_started_session(session_form)
    current_question = interview_client.get_current_question(session["id"]).json()
    move_deadline_to_the_past(session_factory, session["id"])

    late_answer = interview_client.submit_answer(session["id"], current_question["question_id"], "too late")
    expired = interview_client.get_session(session["id"]).json()

    assert late_answer.status_code == HTTPStatus.CONFLICT
    assert "EXPIRED" in late_answer.json()["detail"]
    assert expired["status"] == "EXPIRED"
    assert expired["ended_at"] == expired["expires_at"]
    with session_factory() as db_session:
        assert db_session.get(InterviewSessionPojo, session["id"]).status == SessionStatus.EXPIRED


def test_candidate_cannot_reach_another_candidates_session(interview_client, session_form):
    session = interview_client.create_started_session(session_form)
    other_candidate = interview_client.as_candidate(OTHER_CANDIDATE_EMAIL)

    responses = [
        other_candidate.get_session(session["id"]),
        other_candidate.start_session(session["id"]),
        other_candidate.get_current_question(session["id"]),
        other_candidate.submit_answer(session["id"], 1, "answer"),
        other_candidate.end_session(session["id"]),
    ]

    assert all(response.status_code == HTTPStatus.NOT_FOUND for response in responses)
    assert all(response.json()["code"] == "SESSION_NOT_FOUND" for response in responses)


def test_unknown_session_is_not_found(interview_client):
    response = interview_client.get_session(999_999)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {"code": "SESSION_NOT_FOUND", "detail": "Interview session 999999 does not exist"}
