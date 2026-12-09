from unittest.mock import Mock

import pytest

from app.api.session_question_api import SessionQuestionApi
from app.dao.session_question_dao import SessionQuestionDao
from app.exception.api_exception import ApiException
from app.exception.interview_error_code import InterviewErrorCode
from app.model.enums import QuestionStatus
from app.pojo.session_question_pojo import SessionQuestionPojo

SESSION_ID = 1
QUESTION_ID = 40


@pytest.fixture
def session_question_dao() -> Mock:
    return Mock(spec=SessionQuestionDao)


@pytest.fixture
def session_question_api(session_question_dao: Mock) -> SessionQuestionApi:
    return SessionQuestionApi(session_question_dao)


def build_pending_question() -> SessionQuestionPojo:
    return SessionQuestionPojo(
        session_id=SESSION_ID, question_id=QUESTION_ID, position=1, status=QuestionStatus.PENDING
    )


def test_create_all_numbers_questions_in_order_starting_from_one(session_question_api, session_question_dao):
    session_question_dao.insert_all.side_effect = lambda session_questions: session_questions

    created = session_question_api.create_all(SESSION_ID, [30, 10, 20])

    assert [(row.position, row.question_id) for row in created] == [(1, 30), (2, 10), (3, 20)]
    assert all(row.session_id == SESSION_ID and row.status == QuestionStatus.PENDING for row in created)


def test_get_check_current_returns_first_pending_question(session_question_api, session_question_dao):
    pending = build_pending_question()
    session_question_dao.select_first_pending_by_session_id.return_value = pending

    assert session_question_api.get_check_current(SESSION_ID) is pending
    session_question_dao.select_first_pending_by_session_id.assert_called_once_with(SESSION_ID)


def test_get_check_current_raises_when_no_question_is_pending(session_question_api, session_question_dao):
    session_question_dao.select_first_pending_by_session_id.return_value = None

    with pytest.raises(ApiException) as raised:
        session_question_api.get_check_current(SESSION_ID)
    assert raised.value.error_code == InterviewErrorCode.NO_PENDING_QUESTION


def test_save_answer_marks_question_answered(session_question_api):
    session_question = build_pending_question()

    session_question_api.save_answer(session_question, QUESTION_ID, "Use a hash map")

    assert session_question.status == QuestionStatus.ANSWERED
    assert session_question.answer_text == "Use a hash map"
    assert session_question.answered_at is not None


def test_save_answer_without_text_marks_question_skipped(session_question_api):
    session_question = build_pending_question()

    session_question_api.save_answer(session_question, QUESTION_ID, None)

    assert session_question.status == QuestionStatus.SKIPPED
    assert session_question.answer_text is None


def test_save_answer_rejects_question_that_is_not_current(session_question_api):
    session_question = build_pending_question()

    with pytest.raises(ApiException) as raised:
        session_question_api.save_answer(session_question, QUESTION_ID + 1, "answer")

    assert raised.value.error_code == InterviewErrorCode.QUESTION_NOT_CURRENT
    assert session_question.status == QuestionStatus.PENDING
