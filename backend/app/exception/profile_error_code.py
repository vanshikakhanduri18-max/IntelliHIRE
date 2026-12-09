from http import HTTPStatus

from app.exception.error_code import ErrorCode


class ProfileErrorCode(ErrorCode):
    PROFILE_NOT_FOUND = (HTTPStatus.NOT_FOUND, "Candidate profile of user {user_id} does not exist")
