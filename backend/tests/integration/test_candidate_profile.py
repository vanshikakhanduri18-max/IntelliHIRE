from http import HTTPStatus

import pytest
from sqlalchemy import delete, select

from app.pojo.candidate_profile_pojo import CandidateProfilePojo

EMAIL = "asha.rao@example.com"
PROFILE_FORM = {
    "phone": "+91 98765 43210",
    "college": "IIT Delhi",
    "graduation_year": 2025,
    "experience_years": 1,
    "target_role": "SDE-1",
    "skills": "Python, SQL, React",
    "resume_url": "https://example.com/asha-rao-resume.pdf",
}


@pytest.fixture
def access_token(auth_client) -> str:
    return auth_client.register_and_login(EMAIL)


def load_profile(session_factory, user_id: int) -> CandidateProfilePojo:
    with session_factory() as db_session:
        return db_session.scalar(select(CandidateProfilePojo).where(CandidateProfilePojo.user_id == user_id))


def test_new_user_has_an_empty_profile(auth_client, access_token):
    response = auth_client.get_my_profile(access_token)

    assert response.status_code == HTTPStatus.OK
    profile = response.json()
    assert profile["experience_years"] == 0
    assert all(profile[field] is None for field in PROFILE_FORM if field != "experience_years")


def test_save_profile_stores_and_returns_every_field(auth_client, access_token, session_factory):
    saved = auth_client.save_my_profile(access_token, PROFILE_FORM)

    assert saved.status_code == HTTPStatus.OK
    assert {field: saved.json()[field] for field in PROFILE_FORM} == PROFILE_FORM
    assert auth_client.get_my_profile(access_token).json() == saved.json()
    stored = load_profile(session_factory, saved.json()["user_id"])
    assert (stored.college, stored.resume_url) == ("IIT Delhi", PROFILE_FORM["resume_url"])


def test_save_profile_replaces_the_previous_values(auth_client, access_token):
    auth_client.save_my_profile(access_token, PROFILE_FORM)

    saved = auth_client.save_my_profile(access_token, {"college": "NIT Trichy", "phone": ""}).json()

    assert (saved["college"], saved["phone"], saved["skills"], saved["experience_years"]) == (
        "NIT Trichy",
        None,
        None,
        0,
    )


def test_save_profile_rejects_invalid_values_and_keeps_the_old_profile(auth_client, access_token):
    auth_client.save_my_profile(access_token, PROFILE_FORM)

    response = auth_client.save_my_profile(access_token, PROFILE_FORM | {"experience_years": -2})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert auth_client.get_my_profile(access_token).json()["experience_years"] == 1


def test_profile_endpoints_require_a_login_token(auth_client):
    responses = [
        auth_client.api_client.get("/api/candidate-profiles/me"),
        auth_client.api_client.put("/api/candidate-profiles/me", json=PROFILE_FORM),
    ]

    assert all(response.status_code == HTTPStatus.UNAUTHORIZED for response in responses)
    assert all(response.json()["code"] == "INVALID_TOKEN" for response in responses)


def test_missing_profile_is_reported_and_saving_creates_it(auth_client, access_token, session_factory):
    with session_factory.begin() as db_session:
        db_session.execute(delete(CandidateProfilePojo))

    missing = auth_client.get_my_profile(access_token)
    created = auth_client.save_my_profile(access_token, PROFILE_FORM)

    assert missing.status_code == HTTPStatus.NOT_FOUND
    assert missing.json()["code"] == "PROFILE_NOT_FOUND"
    assert created.status_code == HTTPStatus.OK
    assert auth_client.get_my_profile(access_token).json()["college"] == "IIT Delhi"
