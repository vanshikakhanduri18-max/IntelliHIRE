from datetime import datetime, timedelta

from app.dao.interview_session_dao import InterviewSessionDao
from app.exception.api_exception import ApiException
from app.exception.interview_error_code import InterviewErrorCode
from app.model.enums import QuestionStatus, SessionStatus
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.util.time_util import utc_now


class InterviewSessionApi:
    def __init__(self, interview_session_dao: InterviewSessionDao):
        self.interview_session_dao = interview_session_dao

    def create(self, session: InterviewSessionPojo, total_questions: int) -> InterviewSessionPojo:
        self._set_initial_state(session, total_questions)
        return self.interview_session_dao.insert(session)

    def get_check(self, session_id: int, candidate_id: int) -> InterviewSessionPojo:
        session = self.interview_session_dao.select_by_id_and_candidate_id(session_id, candidate_id)
        if session is None:
            raise ApiException(InterviewErrorCode.SESSION_NOT_FOUND, session_id=session_id)
        self._expire_if_time_is_up(session)
        return session

    def get_check_in_progress(self, session_id: int, candidate_id: int) -> InterviewSessionPojo:
        session = self.get_check(session_id, candidate_id)
        if session.status != SessionStatus.IN_PROGRESS:
            raise ApiException(InterviewErrorCode.SESSION_NOT_IN_PROGRESS, session_id=session_id, status=session.status)
        return session

    def get_history(self, candidate_id: int, page_number: int, page_size: int) -> list[InterviewSessionPojo]:
        sessions = self.interview_session_dao.select_page_by_candidate_id(candidate_id, page_number, page_size)
        for session in sessions:
            self._expire_if_time_is_up(session)
        return sessions

    def start(self, session_id: int, candidate_id: int) -> InterviewSessionPojo:
        session = self.get_check(session_id, candidate_id)
        if session.status != SessionStatus.CREATED:
            raise ApiException(InterviewErrorCode.SESSION_ALREADY_STARTED, session_id=session_id, status=session.status)
        self._start_timer(session)
        return session

    def end(self, session_id: int, candidate_id: int) -> InterviewSessionPojo:
        session = self.get_check_in_progress(session_id, candidate_id)
        self._close(session, SessionStatus.COMPLETED, utc_now())
        return session

    def record_progress(self, session: InterviewSessionPojo, question_status: QuestionStatus) -> None:
        self._count_question(session, question_status)
        if session.answered_count + session.skipped_count == session.total_questions:
            self._close(session, SessionStatus.COMPLETED, utc_now())

    @staticmethod
    def _set_initial_state(session: InterviewSessionPojo, total_questions: int) -> None:
        session.total_questions = total_questions
        session.answered_count = 0
        session.skipped_count = 0
        session.status = SessionStatus.CREATED
        session.created_at = utc_now()

    @staticmethod
    def _start_timer(session: InterviewSessionPojo) -> None:
        session.status = SessionStatus.IN_PROGRESS
        session.started_at = utc_now()
        session.expires_at = session.started_at + timedelta(minutes=session.duration_minutes)

    def _expire_if_time_is_up(self, session: InterviewSessionPojo) -> None:
        if session.status == SessionStatus.IN_PROGRESS and utc_now() >= session.expires_at:
            self._close(session, SessionStatus.EXPIRED, session.expires_at)

    @staticmethod
    def _count_question(session: InterviewSessionPojo, question_status: QuestionStatus) -> None:
        if question_status == QuestionStatus.ANSWERED:
            session.answered_count += 1
        else:
            session.skipped_count += 1

    @staticmethod
    def _close(session: InterviewSessionPojo, final_status: SessionStatus, ended_at: datetime) -> None:
        session.status = final_status
        session.ended_at = ended_at
