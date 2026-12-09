from http import HTTPStatus

from app.exception.error_code import ErrorCode


class AuthErrorCode(ErrorCode):
    EMAIL_ALREADY_REGISTERED = (HTTPStatus.CONFLICT, "Email {email} is already registered")
    INVALID_CREDENTIALS = (HTTPStatus.UNAUTHORIZED, "Email or password is incorrect")
    INVALID_TOKEN = (HTTPStatus.UNAUTHORIZED, "Login token is missing, invalid or expired")
