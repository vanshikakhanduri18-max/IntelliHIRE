from sqlalchemy.exc import IntegrityError

from app.dao.user_dao import UserDao
from app.exception.api_exception import ApiException
from app.exception.auth_error_code import AuthErrorCode
from app.pojo.user_pojo import UserPojo
from app.util.password_util import hash_password, verify_password
from app.util.time_util import utc_now
from app.util.token_util import read_user_id


class UserApi:
    def __init__(self, user_dao: UserDao):
        self.user_dao = user_dao

    def create(self, user: UserPojo, password: str) -> UserPojo:
        user.password_hash = hash_password(password)
        user.created_at = utc_now()
        try:
            return self.user_dao.insert(user)
        except IntegrityError as error:
            raise ApiException(AuthErrorCode.EMAIL_ALREADY_REGISTERED, email=user.email) from error

    def get_check_by_credentials(self, email: str, password: str) -> UserPojo:
        user = self.user_dao.select_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise ApiException(AuthErrorCode.INVALID_CREDENTIALS)
        return user

    def get_check_by_token(self, access_token: str) -> UserPojo:
        user_id = read_user_id(access_token)
        user = None if user_id is None else self.user_dao.select_by_id(user_id)
        if user is None:
            raise ApiException(AuthErrorCode.INVALID_TOKEN)
        return user
