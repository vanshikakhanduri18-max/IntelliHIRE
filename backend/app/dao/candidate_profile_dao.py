from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.pojo.candidate_profile_pojo import CandidateProfilePojo


class CandidateProfileDao(BaseDao[CandidateProfilePojo]):
    pojo_class = CandidateProfilePojo

    def select_by_user_id(self, user_id: int) -> CandidateProfilePojo | None:
        statement = select(CandidateProfilePojo).where(CandidateProfilePojo.user_id == user_id)
        return self.db_session.scalar(statement)
