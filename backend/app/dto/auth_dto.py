from sqlalchemy.orm import Session

from app.api.user_api import UserApi
from app.flow.auth_flow import AuthFlow
from app.helper.conversion_helper import to_token_data, to_user_data, to_user_pojo
from app.model.data.auth_data import TokenData, UserData
from app.model.form.auth_form import LoginForm, RegisterForm
from app.util.token_util import create_access_token
from app.util.transaction_util import transactional


class AuthDto:
    def __init__(self, db_session: Session, auth_flow: AuthFlow, user_api: UserApi):
        self.db_session = db_session
        self.auth_flow = auth_flow
        self.user_api = user_api

    @transactional
    def register(self, form: RegisterForm) -> UserData:
        return to_user_data(self.auth_flow.register(to_user_pojo(form), form.password))

    @transactional
    def login(self, form: LoginForm) -> TokenData:
        user = self.user_api.get_check_by_credentials(form.email, form.password)
        return to_token_data(create_access_token(user.id))

    @transactional
    def get_me(self, access_token: str) -> UserData:
        return to_user_data(self.user_api.get_check_by_token(access_token))
