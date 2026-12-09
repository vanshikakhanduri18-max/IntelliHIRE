from sqlalchemy import func, select

from app.dao.base_dao import BaseDao
from app.model.enums import Difficulty, InterviewRound
from app.pojo.question_pojo import QuestionPojo


class QuestionDao(BaseDao[QuestionPojo]):
    pojo_class = QuestionPojo

    def select_random(
        self,
        company_id: int,
        role_id: int,
        interview_round: InterviewRound,
        difficulty: Difficulty,
        limit: int,
    ) -> list[QuestionPojo]:
        statement = (
            select(QuestionPojo)
            .where(
                QuestionPojo.company_id == company_id,
                QuestionPojo.role_id == role_id,
                QuestionPojo.round == interview_round,
                QuestionPojo.difficulty == difficulty,
            )
            .order_by(func.random())
            .limit(limit)
        )
        return list(self.db_session.scalars(statement))

    def select_by_question_text(self, company_id: int, role_id: int, question_text: str) -> QuestionPojo | None:
        statement = (
            select(QuestionPojo)
            .where(
                QuestionPojo.company_id == company_id,
                QuestionPojo.role_id == role_id,
                QuestionPojo.question_text == question_text,
            )
            .limit(1)
        )
        return self.db_session.scalar(statement)
