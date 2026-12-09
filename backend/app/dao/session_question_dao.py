from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.model.enums import QuestionStatus
from app.pojo.session_question_pojo import SessionQuestionPojo


class SessionQuestionDao(BaseDao[SessionQuestionPojo]):
    pojo_class = SessionQuestionPojo

    def select_first_pending_by_session_id(self, session_id: int) -> SessionQuestionPojo | None:
        statement = (
            select(SessionQuestionPojo)
            .where(
                SessionQuestionPojo.session_id == session_id,
                SessionQuestionPojo.status == QuestionStatus.PENDING,
            )
            .order_by(SessionQuestionPojo.position)
            .limit(1)
        )
        return self.db_session.scalar(statement)
