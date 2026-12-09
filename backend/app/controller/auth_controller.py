from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import AuthDtoDependency, CurrentUser
from app.model.data.auth_data import TokenData, UserData
from app.model.form.auth_form import LoginForm, RegisterForm

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", status_code=HTTPStatus.CREATED)
def register(form: RegisterForm, auth_dto: AuthDtoDependency) -> UserData:
    return auth_dto.register(form)


@router.post("/login")
def login(form: LoginForm, auth_dto: AuthDtoDependency) -> TokenData:
    return auth_dto.login(form)


@router.get("/me")
def get_me(current_user: CurrentUser) -> UserData:
    return current_user
