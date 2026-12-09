from unittest.mock import Mock

import pytest

from app.api.company_api import CompanyApi
from app.api.job_role_api import JobRoleApi
from app.api.question_api import QuestionApi
from app.dao.company_dao import CompanyDao
from app.dao.job_role_dao import JobRoleDao
from app.dao.question_dao import QuestionDao
from app.exception.api_exception import ApiException
from app.exception.question_bank_error_code import QuestionBankErrorCode
from app.model.enums import Difficulty, InterviewRound
from app.pojo.company_pojo import CompanyPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo


def test_company_get_check_returns_existing_company():
    company_dao = Mock(spec=CompanyDao)
    company_dao.select_by_id.return_value = CompanyPojo(id=1, name="Amazon")

    assert CompanyApi(company_dao).get_check(1).name == "Amazon"


def test_company_get_check_raises_for_unknown_company():
    company_dao = Mock(spec=CompanyDao)
    company_dao.select_by_id.return_value = None

    with pytest.raises(ApiException) as raised:
        CompanyApi(company_dao).get_check(99)
    assert raised.value.error_code == QuestionBankErrorCode.COMPANY_NOT_FOUND


def test_role_get_check_in_company_returns_role_of_that_company():
    job_role_dao = Mock(spec=JobRoleDao)
    job_role_dao.select_by_id.return_value = JobRolePojo(id=5, company_id=1, title="SDE-1")

    assert JobRoleApi(job_role_dao).get_check_in_company(role_id=5, company_id=1).title == "SDE-1"


@pytest.mark.parametrize("stored_role", [None, JobRolePojo(id=5, company_id=2, title="SDE-1")])
def test_role_get_check_in_company_raises_when_role_is_missing_or_belongs_elsewhere(stored_role):
    job_role_dao = Mock(spec=JobRoleDao)
    job_role_dao.select_by_id.return_value = stored_role

    with pytest.raises(ApiException) as raised:
        JobRoleApi(job_role_dao).get_check_in_company(role_id=5, company_id=1)

    assert raised.value.error_code == QuestionBankErrorCode.ROLE_NOT_FOUND


def test_question_get_check_raises_for_unknown_question():
    question_dao = Mock(spec=QuestionDao)
    question_dao.select_by_id.return_value = None

    with pytest.raises(ApiException) as raised:
        QuestionApi(question_dao).get_check(42)

    assert raised.value.error_code == QuestionBankErrorCode.QUESTION_NOT_FOUND


def test_get_check_random_questions_returns_questions_for_the_filters():
    question_dao = Mock(spec=QuestionDao)
    question_dao.select_random.return_value = [QuestionPojo(id=1), QuestionPojo(id=2)]

    questions = QuestionApi(question_dao).get_check_random_questions(
        company_id=1, role_id=2, interview_round=InterviewRound.CODING, difficulty=Difficulty.HARD, count=5
    )

    assert [question.id for question in questions] == [1, 2]
    question_dao.select_random.assert_called_once_with(1, 2, InterviewRound.CODING, Difficulty.HARD, 5)


def test_get_check_random_questions_raises_when_bank_has_no_match():
    question_dao = Mock(spec=QuestionDao)
    question_dao.select_random.return_value = []

    with pytest.raises(ApiException) as raised:
        QuestionApi(question_dao).get_check_random_questions(
            company_id=1, role_id=2, interview_round=InterviewRound.HR, difficulty=Difficulty.EASY, count=5
        )

    assert raised.value.error_code == QuestionBankErrorCode.NO_QUESTIONS_AVAILABLE
    assert raised.value.message == "No EASY HR questions are available for this company and role"


def test_company_get_or_create_reuses_an_existing_company():
    company_dao = Mock(spec=CompanyDao)
    company_dao.select_by_name.return_value = CompanyPojo(id=1, name="Amazon")

    assert CompanyApi(company_dao).get_or_create("Amazon").id == 1
    company_dao.insert.assert_not_called()


def test_company_get_or_create_inserts_a_missing_company():
    company_dao = Mock(spec=CompanyDao)
    company_dao.select_by_name.return_value = None
    company_dao.insert.side_effect = lambda company: company

    assert CompanyApi(company_dao).get_or_create("Microsoft").name == "Microsoft"
    company_dao.insert.assert_called_once()


def test_role_get_or_create_inserts_a_role_missing_in_that_company():
    job_role_dao = Mock(spec=JobRoleDao)
    job_role_dao.select_by_company_id_and_title.return_value = None
    job_role_dao.insert.side_effect = lambda role: role

    role = JobRoleApi(job_role_dao).get_or_create(company_id=1, title="SDE-2")

    assert (role.company_id, role.title) == (1, "SDE-2")
    job_role_dao.select_by_company_id_and_title.assert_called_once_with(1, "SDE-2")


def test_create_if_missing_inserts_a_new_question():
    question_dao = Mock(spec=QuestionDao)
    question_dao.select_by_question_text.return_value = None
    question = QuestionPojo(company_id=1, role_id=2, question_text="What is a deadlock?")

    assert QuestionApi(question_dao).create_if_missing(question) is True
    question_dao.insert.assert_called_once_with(question)


def test_create_if_missing_skips_a_question_the_role_already_has():
    question_dao = Mock(spec=QuestionDao)
    question_dao.select_by_question_text.return_value = QuestionPojo(id=5)

    created = QuestionApi(question_dao).create_if_missing(QuestionPojo(company_id=1, role_id=2, question_text="Q"))

    assert created is False
    question_dao.select_by_question_text.assert_called_once_with(1, 2, "Q")
    question_dao.insert.assert_not_called()
