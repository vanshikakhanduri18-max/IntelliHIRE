from http import HTTPStatus

from app.exception.error_code import ErrorCode


class InterviewErrorCode(ErrorCode):
    SESSION_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Interview session {session_id} does not exist")
    SESSION_ALREADY_STARTED = (HTTPStatus.CONFLICT, "Interview session {session_id} is already {status}")
    SESSION_NOT_IN_PROGRESS = (
        HTTPStatus.CONFLICT,
        "Interview session {session_id} is {status}, not IN_PROGRESS",
    )
    NO_PENDING_QUESTION = (HTTPStatus.CONFLICT, "Interview session {session_id} has no pending question")
    QUESTION_NOT_CURRENT = (
        HTTPStatus.CONFLICT,
        "Question {question_id} is not the current question of this session",
    )
