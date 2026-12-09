from http import HTTPStatus

from app.exception.error_code import ErrorCode


class QuestionBankErrorCode(ErrorCode):
    COMPANY_NOT_FOUND = (HTTPStatus.BAD_REQUEST, "Company {company_id} does not exist")
    ROLE_NOT_FOUND = (HTTPStatus.BAD_REQUEST, "Role {role_id} does not exist for company {company_id}")
    QUESTION_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Question {question_id} does not exist")
    NO_QUESTIONS_AVAILABLE = (
        HTTPStatus.BAD_REQUEST,
        "No {difficulty} {interview_round} questions are available for this company and role",
    )
