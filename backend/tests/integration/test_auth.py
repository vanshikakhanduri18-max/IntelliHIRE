from http import HTTPStatus

from sqlalchemy import delete, select

from app.pojo.candidate_profile_pojo import CandidateProfilePojo
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.user_pojo import UserPojo
from tests.support.auth_client import PASSWORD
from tests.support.interview_client import InterviewClient

EMAIL = "asha.rao@example.com"


def load_user(session_factory, email: str) -> UserPojo | None:
    with session_factory() as db_session:
        return db_session.scalar(select(UserPojo).where(UserPojo.email == email))


def test_register_returns_the_new_user_without_any_password(auth_client, session_factory):
    response = auth_client.register(EMAIL, full_name="Asha Rao")

    assert response.status_code == HTTPStatus.CREATED
    user = response.json()
    assert set(user) == {"id", "email", "full_name", "created_at"}
    assert (user["email"], user["full_name"]) == (EMAIL, "Asha Rao")
    stored = load_user(session_factory, EMAIL)
    assert stored.password_hash.startswith("$argon2")
    assert PASSWORD not in stored.password_hash


def test_register_creates_an_empty_candidate_profile(auth_client, session_factory):
    user_id = auth_client.register(EMAIL).json()["id"]

    with session_factory() as db_session:
        profile = db_session.scalar(select(CandidateProfilePojo).where(CandidateProfilePojo.user_id == user_id))

    assert (profile.experience_years, profile.college) == (0, None)


def test_register_stores_the_email_in_lower_case(auth_client, session_factory):
    response = auth_client.register("Asha.Rao@Example.COM")

    assert response.json()["email"] == EMAIL
    assert load_user(session_factory, EMAIL) is not None


def test_register_rejects_an_email_that_is_already_registered_in_any_case(auth_client):
    auth_client.register(EMAIL)

    response = auth_client.register(EMAIL.upper())

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {"code": "EMAIL_ALREADY_REGISTERED", "detail": f"Email {EMAIL} is already registered"}


def test_register_rejects_a_short_password(auth_client, session_factory):
    response = auth_client.register(EMAIL, password="short")

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert load_user(session_factory, EMAIL) is None


def test_login_returns_a_bearer_token_that_opens_the_dashboard(auth_client):
    user_id = auth_client.register(EMAIL).json()["id"]

    token = auth_client.login(EMAIL.upper()).json()
    me = auth_client.get_me(token["access_token"])

    assert token["token_type"] == "bearer"
    assert me.status_code == HTTPStatus.OK
    assert (me.json()["id"], me.json()["email"]) == (user_id, EMAIL)


def test_login_gives_the_same_answer_for_a_wrong_password_and_an_unknown_email(auth_client):
    auth_client.register(EMAIL)

    wrong_password = auth_client.login(EMAIL, password="wrong-password")
    unknown_email = auth_client.login("nobody@example.com")

    assert wrong_password.status_code == unknown_email.status_code == HTTPStatus.UNAUTHORIZED
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.json()["code"] == "INVALID_CREDENTIALS"


def test_me_rejects_a_missing_or_invalid_token(auth_client):
    responses = [
        auth_client.api_client.get("/api/auth/me"),
        auth_client.get_me("not-a-token"),
        auth_client.api_client.get("/api/auth/me", headers={"Authorization": "Basic YWxhZGRpbjpvcGVu"}),
    ]

    assert all(response.status_code == HTTPStatus.UNAUTHORIZED for response in responses)
    assert all(response.json()["code"] == "INVALID_TOKEN" for response in responses)


def test_token_of_a_deleted_user_is_rejected(auth_client, session_factory):
    access_token = auth_client.register_and_login(EMAIL)
    user_id = auth_client.get_me(access_token).json()["id"]
    with session_factory.begin() as db_session:
        db_session.execute(delete(CandidateProfilePojo).where(CandidateProfilePojo.user_id == user_id))
        db_session.execute(delete(UserPojo).where(UserPojo.id == user_id))

    response = auth_client.get_me(access_token)

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()["code"] == "INVALID_TOKEN"


def test_interview_created_with_a_login_token_belongs_to_that_user(auth_client, session_form, session_factory):
    access_token = auth_client.register_and_login(EMAIL)
    user_id = auth_client.get_me(access_token).json()["id"]

    response = InterviewClient(auth_client.api_client, access_token).create_session(session_form)

    assert response.status_code == HTTPStatus.CREATED
    with session_factory() as db_session:
        assert db_session.get(InterviewSessionPojo, response.json()["id"]).candidate_id == user_id


def test_frontend_origin_is_allowed_to_call_the_api(auth_client):
    response = auth_client.api_client.options(
        "/api/auth/login",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )

    assert response.status_code == HTTPStatus.OK
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_other_origins_are_not_allowed(auth_client):
    response = auth_client.api_client.get("/api/auth/me", headers={"Origin": "https://evil.example.com"})

    assert "access-control-allow-origin" not in response.headers
