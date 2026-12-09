from app.dao.candidate_profile_dao import CandidateProfileDao
from app.exception.api_exception import ApiException
from app.exception.profile_error_code import ProfileErrorCode
from app.pojo.candidate_profile_pojo import CandidateProfilePojo
from app.util.time_util import utc_now


class CandidateProfileApi:
    def __init__(self, candidate_profile_dao: CandidateProfileDao):
        self.candidate_profile_dao = candidate_profile_dao

    def create_empty(self, user_id: int) -> CandidateProfilePojo:
        return self._create(CandidateProfilePojo(user_id=user_id, experience_years=0))

    def get_check_by_user_id(self, user_id: int) -> CandidateProfilePojo:
        profile = self.candidate_profile_dao.select_by_user_id(user_id)
        if profile is None:
            raise ApiException(ProfileErrorCode.PROFILE_NOT_FOUND, user_id=user_id)
        return profile

    def save(self, profile: CandidateProfilePojo) -> CandidateProfilePojo:
        existing_profile = self.candidate_profile_dao.select_by_user_id(profile.user_id)
        if existing_profile is None:
            return self._create(profile)
        self._copy_details(profile, existing_profile)
        existing_profile.updated_at = utc_now()
        return existing_profile

    def _create(self, profile: CandidateProfilePojo) -> CandidateProfilePojo:
        profile.updated_at = utc_now()
        return self.candidate_profile_dao.insert(profile)

    @staticmethod
    def _copy_details(source: CandidateProfilePojo, target: CandidateProfilePojo) -> None:
        target.phone = source.phone
        target.college = source.college
        target.graduation_year = source.graduation_year
        target.experience_years = source.experience_years
        target.target_role = source.target_role
        target.skills = source.skills
        target.resume_url = source.resume_url
