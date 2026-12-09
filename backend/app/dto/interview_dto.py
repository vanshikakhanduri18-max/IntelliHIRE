from sqlalchemy.orm import Session

from app.api.interview_session_api import InterviewSessionApi
from app.flow.interview_flow import InterviewFlow
from app.helper.conversion_helper import (
    to_current_question_data,
    to_interview_session_data,
    to_interview_session_pojo,
    to_setup_options_data,
)
from app.model.data.interview_data import CurrentQuestionData, InterviewSessionData, SetupOptionsData
from app.model.form.interview_form import AnswerForm, InterviewSessionForm, SessionHistoryForm
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.util.transaction_util import transactional


class InterviewDto:
    def __init__(self, db_session: Session, interview_flow: InterviewFlow, interview_session_api: InterviewSessionApi):
        self.db_session = db_session
        self.interview_flow = interview_flow
        self.interview_session_api = interview_session_api

    @transactional
    def get_setup_options(self) -> SetupOptionsData:
        companies, roles = self.interview_flow.get_setup_options()
        return to_setup_options_data(companies, roles)

    @transactional
    def create_session(self, candidate_id: int, form: InterviewSessionForm) -> InterviewSessionData:
        session = to_interview_session_pojo(candidate_id, form)
        return self._to_session_data(self.interview_flow.create_session(session))

    @transactional
    def get_session(self, session_id: int, candidate_id: int) -> InterviewSessionData:
        return self._to_session_data(self.interview_session_api.get_check(session_id, candidate_id))

    @transactional
    def get_session_history(self, candidate_id: int, form: SessionHistoryForm) -> list[InterviewSessionData]:
        sessions = self.interview_session_api.get_history(candidate_id, form.page_number, form.page_size)
        return [self._to_session_data(session) for session in sessions]

    @transactional
    def start_session(self, session_id: int, candidate_id: int) -> InterviewSessionData:
        return self._to_session_data(self.interview_session_api.start(session_id, candidate_id))

    @transactional
    def get_current_question(self, session_id: int, candidate_id: int) -> CurrentQuestionData:
        session, session_question, question = self.interview_flow.get_current_question(session_id, candidate_id)
        return to_current_question_data(session, session_question, question)

    @transactional
    def submit_answer(self, session_id: int, candidate_id: int, form: AnswerForm) -> InterviewSessionData:
        answer_text = form.answer_text or None
        session = self.interview_flow.submit_answer(session_id, candidate_id, form.question_id, answer_text)
        return self._to_session_data(session)

    @transactional
    def end_session(self, session_id: int, candidate_id: int) -> InterviewSessionData:
        return self._to_session_data(self.interview_session_api.end(session_id, candidate_id))

    def _to_session_data(self, session: InterviewSessionPojo) -> InterviewSessionData:
        company, role = self.interview_flow.get_company_and_role(session)
        return to_interview_session_data(session, company, role)
