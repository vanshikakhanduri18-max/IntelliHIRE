from sqlalchemy.orm import Session

from app.api.candidate_profile_api import CandidateProfileApi
from app.helper.conversion_helper import to_candidate_profile_data, to_candidate_profile_pojo
from app.model.data.candidate_profile_data import CandidateProfileData
from app.model.form.candidate_profile_form import CandidateProfileForm
from app.util.transaction_util import transactional


class CandidateProfileDto:
    def __init__(self, db_session: Session, candidate_profile_api: CandidateProfileApi):
        self.db_session = db_session
        self.candidate_profile_api = candidate_profile_api

    @transactional
    def get_my_profile(self, user_id: int) -> CandidateProfileData:
        return to_candidate_profile_data(self.candidate_profile_api.get_check_by_user_id(user_id))

    @transactional
    def save_my_profile(self, user_id: int, form: CandidateProfileForm) -> CandidateProfileData:
        profile = to_candidate_profile_pojo(user_id, form)
        return to_candidate_profile_data(self.candidate_profile_api.save(profile))
