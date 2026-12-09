from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.pojo.interview_session_pojo import InterviewSessionPojo


class InterviewSessionDao(BaseDao[InterviewSessionPojo]):
    pojo_class = InterviewSessionPojo

    def select_by_id_and_candidate_id(self, session_id: int, candidate_id: int) -> InterviewSessionPojo | None:
        statement = select(InterviewSessionPojo).where(
            InterviewSessionPojo.id == session_id,
            InterviewSessionPojo.candidate_id == candidate_id,
        )
        return self.db_session.scalar(statement)

    def select_page_by_candidate_id(
        self, candidate_id: int, page_number: int, page_size: int
    ) -> list[InterviewSessionPojo]:
        statement = (
            select(InterviewSessionPojo)
            .where(InterviewSessionPojo.candidate_id == candidate_id)
            .order_by(InterviewSessionPojo.created_at.desc(), InterviewSessionPojo.id.desc())
            .offset((page_number - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db_session.scalars(statement))
