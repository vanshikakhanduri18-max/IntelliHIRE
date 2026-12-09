from app.dao.question_dao import QuestionDao
from app.exception.api_exception import ApiException
from app.exception.question_bank_error_code import QuestionBankErrorCode
from app.model.enums import Difficulty, InterviewRound
from app.pojo.question_pojo import QuestionPojo


class QuestionApi:
    def __init__(self, question_dao: QuestionDao):
        self.question_dao = question_dao

    def get_check(self, question_id: int) -> QuestionPojo:
        question = self.question_dao.select_by_id(question_id)
        if question is None:
            raise ApiException(QuestionBankErrorCode.QUESTION_NOT_FOUND, question_id=question_id)
        return question

    def get_check_random_questions(
        self,
        company_id: int,
        role_id: int,
        interview_round: InterviewRound,
        difficulty: Difficulty,
        count: int,
    ) -> list[QuestionPojo]:
        questions = self.question_dao.select_random(company_id, role_id, interview_round, difficulty, count)
        if not questions:
            raise ApiException(
                QuestionBankErrorCode.NO_QUESTIONS_AVAILABLE,
                difficulty=difficulty,
                interview_round=interview_round,
            )
        return questions

    def create_if_missing(self, question: QuestionPojo) -> bool:
        if self._exists(question):
            return False
        self.question_dao.insert(question)
        return True

    def _exists(self, question: QuestionPojo) -> bool:
        existing = self.question_dao.select_by_question_text(
            question.company_id, question.role_id, question.question_text
        )
        return existing is not None
