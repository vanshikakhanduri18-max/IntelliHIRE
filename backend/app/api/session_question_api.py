from app.dao.session_question_dao import SessionQuestionDao
from app.exception.api_exception import ApiException
from app.exception.interview_error_code import InterviewErrorCode
from app.model.enums import QuestionStatus
from app.pojo.session_question_pojo import SessionQuestionPojo
from app.util.time_util import utc_now


class SessionQuestionApi:
    def __init__(self, session_question_dao: SessionQuestionDao):
        self.session_question_dao = session_question_dao

    def create_all(self, session_id: int, question_ids: list[int]) -> list[SessionQuestionPojo]:
        session_questions = [
            self._new_session_question(session_id, question_id, position)
            for position, question_id in enumerate(question_ids, start=1)
        ]
        return self.session_question_dao.insert_all(session_questions)

    def get_check_current(self, session_id: int) -> SessionQuestionPojo:
        session_question = self.session_question_dao.select_first_pending_by_session_id(session_id)
        if session_question is None:
            raise ApiException(InterviewErrorCode.NO_PENDING_QUESTION, session_id=session_id)
        return session_question

    def save_answer(self, session_question: SessionQuestionPojo, question_id: int, answer_text: str | None) -> None:
        self._check_is_current(session_question, question_id)
        session_question.status = QuestionStatus.ANSWERED if answer_text else QuestionStatus.SKIPPED
        session_question.answer_text = answer_text
        session_question.answered_at = utc_now()

    @staticmethod
    def _new_session_question(session_id: int, question_id: int, position: int) -> SessionQuestionPojo:
        return SessionQuestionPojo(
            session_id=session_id,
            question_id=question_id,
            position=position,
            status=QuestionStatus.PENDING,
        )

    @staticmethod
    def _check_is_current(session_question: SessionQuestionPojo, question_id: int) -> None:
        if session_question.question_id != question_id:
            raise ApiException(InterviewErrorCode.QUESTION_NOT_CURRENT, question_id=question_id)
