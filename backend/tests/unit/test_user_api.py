from unittest.mock import Mock

import pytest
from sqlalchemy.exc import IntegrityError

from app.api.user_api import UserApi
from app.dao.user_dao import UserDao
from app.exception.api_exception import ApiException
from app.exception.auth_error_code import AuthErrorCode
from app.pojo.user_pojo import UserPojo
from app.util.password_util import hash_password, verify_password
from app.util.token_util import create_access_token

USER_ID = 3
EMAIL = "candidate@example.com"
PASSWORD = "correct-horse-battery"


@pytest.fixture
def user_dao() -> Mock:
    return Mock(spec=UserDao)


@pytest.fixture
def user_api(user_dao: Mock) -> UserApi:
    return UserApi(user_dao)


@pytest.fixture
def stored_user(user_dao: Mock) -> UserPojo:
    user = UserPojo(id=USER_ID, email=EMAIL, full_name="Asha Rao", password_hash=hash_password(PASSWORD))
    user_dao.select_by_email.return_value = user
    user_dao.select_by_id.return_value = user
    return user


def assert_raises_error(error_code: AuthErrorCode, action, *args: object) -> ApiException:
    with pytest.raises(ApiException) as raised:
        action(*args)
    assert raised.value.error_code == error_code
    return raised.value


def test_create_stores_only_a_hash_of_the_password(user_api, user_dao):
    user_dao.insert.side_effect = lambda user: user

    created = user_api.create(UserPojo(email=EMAIL, full_name="Asha Rao"), PASSWORD)

    assert created.password_hash != PASSWORD
    assert verify_password(PASSWORD, created.password_hash)
    assert created.created_at is not None
    user_dao.insert.assert_called_once_with(created)


def test_create_reports_an_email_the_unique_constraint_rejects(user_api, user_dao):
    user_dao.insert.side_effect = IntegrityError("INSERT INTO users", {}, Exception("uq_users_email"))

    error = assert_raises_error(
        AuthErrorCode.EMAIL_ALREADY_REGISTERED, user_api.create, UserPojo(email=EMAIL, full_name="Copy"), PASSWORD
    )

    assert EMAIL in error.message


def test_get_check_by_credentials_returns_the_user_for_the_right_password(user_api, stored_user):
    assert user_api.get_check_by_credentials(EMAIL, PASSWORD) is stored_user


def test_get_check_by_credentials_gives_the_same_error_for_wrong_password_and_unknown_email(
    user_api, user_dao, stored_user
):
    wrong_password = assert_raises_error(
        AuthErrorCode.INVALID_CREDENTIALS, user_api.get_check_by_credentials, EMAIL, "wrong-password"
    )
    user_dao.select_by_email.return_value = None
    unknown_email = assert_raises_error(
        AuthErrorCode.INVALID_CREDENTIALS, user_api.get_check_by_credentials, "nobody@example.com", PASSWORD
    )

    assert wrong_password.message == unknown_email.message


def test_get_check_by_token_returns_the_user_of_the_token(user_api, user_dao, stored_user):
    assert user_api.get_check_by_token(create_access_token(USER_ID)) is stored_user
    user_dao.select_by_id.assert_called_once_with(USER_ID)


def test_get_check_by_token_rejects_an_invalid_token_without_querying(user_api, user_dao):
    assert_raises_error(AuthErrorCode.INVALID_TOKEN, user_api.get_check_by_token, "not-a-token")

    user_dao.select_by_id.assert_not_called()


def test_get_check_by_token_rejects_the_token_of_a_deleted_user(user_api, user_dao):
    user_dao.select_by_id.return_value = None

    assert_raises_error(AuthErrorCode.INVALID_TOKEN, user_api.get_check_by_token, create_access_token(USER_ID))
