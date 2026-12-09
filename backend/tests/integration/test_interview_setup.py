from http import HTTPStatus

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.api.session_question_api import SessionQuestionApi
from app.exception.api_exception import ApiException
from app.exception.interview_error_code import InterviewErrorCode
from app.model.enums import QuestionStatus
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.session_question_pojo import SessionQuestionPojo


def count_sessions(session_factory: sessionmaker[Session]) -> int:
    with session_factory() as db_session:
        return db_session.scalar(select(func.count()).select_from(InterviewSessionPojo))


def test_setup_options_list_each_company_with_its_own_roles(interview_client, question_bank):
    response = interview_client.get_setup_options()

    assert response.status_code == HTTPStatus.OK
    companies = {company["name"]: company for company in response.json()["companies"]}
    assert [role["title"] for role in companies["Amazon"]["roles"]] == ["SDE-1"]
    assert [role["title"] for role in companies["Google"]["roles"]] == ["SWE"]


def test_setup_options_list_rounds_difficulties_and_question_limits(interview_client, question_bank):
    options = interview_client.get_setup_options().json()

    assert options["rounds"] == ["HR", "TECHNICAL", "CODING", "SYSTEM_DESIGN", "BEHAVIORAL"]
    assert options["difficulties"] == ["EASY", "MEDIUM", "HARD"]
    assert options["durations"] == [
        {"minutes": 15, "max_questions": 5},
        {"minutes": 30, "max_questions": 10},
        {"minutes": 60, "max_questions": 20},
    ]


def test_create_session_saves_the_configuration_as_created(interview_client, session_form):
    response = interview_client.create_session(session_form)

    assert response.status_code == HTTPStatus.CREATED
    session = response.json()
    assert session["status"] == "CREATED"
    assert {field: session[field] for field in session_form} == session_form
    assert (session["company_name"], session["role_title"]) == ("Amazon", "SDE-1")
    assert (session["total_questions"], session["answered_count"], session["skipped_count"]) == (3, 0, 0)
    assert session["started_at"] is None
    assert session["remaining_seconds"] is None


def test_create_session_stores_the_drawn_questions_in_order(
    interview_client, session_form, session_factory, question_bank
):
    session_id = interview_client.create_session(session_form).json()["id"]

    with session_factory() as db_session:
        statement = select(SessionQuestionPojo).where(SessionQuestionPojo.session_id == session_id)
        stored = db_session.scalars(statement.order_by(SessionQuestionPojo.position)).all()

    assert [row.position for row in stored] == [1, 2, 3]
    assert sorted(row.question_id for row in stored) == sorted(question_bank.question_ids)
    assert all(row.status == QuestionStatus.PENDING for row in stored)


def test_create_session_uses_the_available_questions_when_the_bank_has_fewer(interview_client, session_form):
    session = interview_client.create_session(session_form | {"max_questions": 5}).json()

    assert (session["max_questions"], session["total_questions"]) == (5, 3)


def test_create_session_rejects_an_unknown_company(interview_client, session_form):
    response = interview_client.create_session(session_form | {"company_id": 9999})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == {"code": "COMPANY_NOT_FOUND", "detail": "Company 9999 does not exist"}


def test_create_session_rejects_a_role_of_another_company(interview_client, session_form, question_bank):
    response = interview_client.create_session(session_form | {"role_id": question_bank.other_company_role_id})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json()["code"] == "ROLE_NOT_FOUND"


def test_create_session_rejects_a_combination_without_questions(interview_client, session_form, session_factory):
    response = interview_client.create_session(session_form | {"difficulty": "HARD"})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json()["code"] == "NO_QUESTIONS_AVAILABLE"
    assert count_sessions(session_factory) == 0


def test_create_session_rejects_more_questions_than_the_duration_allows(interview_client, session_form):
    response = interview_client.create_session(session_form | {"duration_minutes": 15, "max_questions": 6})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert "15-minute interview allows at most 5 questions" in response.text


def test_create_session_rejects_an_unsupported_duration(interview_client, session_form):
    response = interview_client.create_session(session_form | {"duration_minutes": 45})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


def test_create_session_requires_a_login_token(interview_client, session_form):
    response = interview_client.api_client.post("/api/interviews", json=session_form)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["code"] == "INVALID_TOKEN"


def test_failure_after_saving_rolls_back_the_whole_session(
    interview_client, session_form, session_factory, monkeypatch
):
    def fail_to_store_questions(*_args: object, **_kwargs: object) -> None:
        raise ApiException(InterviewErrorCode.NO_PENDING_QUESTION, session_id=0)

    monkeypatch.setattr(SessionQuestionApi, "create_all", fail_to_store_questions)

    response = interview_client.create_session(session_form)

    assert response.status_code == HTTPStatus.CONFLICT
    assert count_sessions(session_factory) == 0
