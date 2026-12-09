from datetime import timedelta
from unittest.mock import Mock

import pytest

from app.api.candidate_profile_api import CandidateProfileApi
from app.dao.candidate_profile_dao import CandidateProfileDao
from app.exception.api_exception import ApiException
from app.exception.profile_error_code import ProfileErrorCode
from app.pojo.candidate_profile_pojo import CandidateProfilePojo
from app.util.time_util import utc_now

USER_ID = 3


@pytest.fixture
def candidate_profile_dao() -> Mock:
    profile_dao = Mock(spec=CandidateProfileDao)
    profile_dao.insert.side_effect = lambda profile: profile
    return profile_dao


@pytest.fixture
def candidate_profile_api(candidate_profile_dao: Mock) -> CandidateProfileApi:
    return CandidateProfileApi(candidate_profile_dao)


def build_profile_details(**overrides: object) -> CandidateProfilePojo:
    fields = {
        "user_id": USER_ID,
        "phone": "+91 98765 43210",
        "college": "IIT Delhi",
        "graduation_year": 2025,
        "experience_years": 1,
        "target_role": "SDE-1",
        "skills": "Python, SQL",
        "resume_url": "https://example.com/resume.pdf",
    }
    return CandidateProfilePojo(**(fields | overrides))


def test_create_empty_inserts_a_profile_with_no_details(candidate_profile_api, candidate_profile_dao):
    profile = candidate_profile_api.create_empty(USER_ID)

    assert (profile.user_id, profile.experience_years, profile.college, profile.skills) == (USER_ID, 0, None, None)
    assert profile.updated_at is not None
    candidate_profile_dao.insert.assert_called_once_with(profile)


def test_get_check_by_user_id_raises_when_the_user_has_no_profile(candidate_profile_api, candidate_profile_dao):
    candidate_profile_dao.select_by_user_id.return_value = None

    with pytest.raises(ApiException) as raised:
        candidate_profile_api.get_check_by_user_id(USER_ID)

    assert raised.value.error_code == ProfileErrorCode.PROFILE_NOT_FOUND


def test_save_updates_the_existing_profile_in_place(candidate_profile_api, candidate_profile_dao):
    last_week = utc_now() - timedelta(days=7)
    existing_profile = build_profile_details(id=9, college="Old College", updated_at=last_week)
    candidate_profile_dao.select_by_user_id.return_value = existing_profile

    saved = candidate_profile_api.save(build_profile_details(college="New College", skills=None))

    assert saved is existing_profile
    assert (saved.id, saved.college, saved.skills) == (9, "New College", None)
    assert saved.updated_at > last_week
    candidate_profile_dao.insert.assert_not_called()


def test_save_creates_the_profile_when_the_user_has_none(candidate_profile_api, candidate_profile_dao):
    candidate_profile_dao.select_by_user_id.return_value = None
    details = build_profile_details()

    saved = candidate_profile_api.save(details)

    assert saved is details
    assert saved.updated_at is not None
    candidate_profile_dao.insert.assert_called_once_with(details)
