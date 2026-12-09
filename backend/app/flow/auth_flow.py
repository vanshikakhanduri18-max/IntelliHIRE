from app.api.candidate_profile_api import CandidateProfileApi
from app.api.user_api import UserApi
from app.pojo.user_pojo import UserPojo


class AuthFlow:
    def __init__(self, user_api: UserApi, candidate_profile_api: CandidateProfileApi):
        self.user_api = user_api
        self.candidate_profile_api = candidate_profile_api

    def register(self, user: UserPojo, password: str) -> UserPojo:
        self.user_api.create(user, password)
        self.candidate_profile_api.create_empty(user.id)
        return user
