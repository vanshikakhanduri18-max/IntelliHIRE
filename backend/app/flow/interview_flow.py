from app.api.company_api import CompanyApi
from app.api.interview_session_api import InterviewSessionApi
from app.api.job_role_api import JobRoleApi
from app.api.question_api import QuestionApi
from app.api.session_question_api import SessionQuestionApi
from app.pojo.company_pojo import CompanyPojo
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo
from app.pojo.session_question_pojo import SessionQuestionPojo


class InterviewFlow:
    def __init__(
        self,
        company_api: CompanyApi,
        job_role_api: JobRoleApi,
        question_api: QuestionApi,
        interview_session_api: InterviewSessionApi,
        session_question_api: SessionQuestionApi,
    ):
        self.company_api = company_api
        self.job_role_api = job_role_api
        self.question_api = question_api
        self.interview_session_api = interview_session_api
        self.session_question_api = session_question_api

    def get_setup_options(self) -> tuple[list[CompanyPojo], list[JobRolePojo]]:
        return self.company_api.get_all(), self.job_role_api.get_all()

    def create_session(self, session: InterviewSessionPojo) -> InterviewSessionPojo:
        self._check_company_offers_role(session.company_id, session.role_id)
        questions = self._pick_questions(session)
        self.interview_session_api.create(session, total_questions=len(questions))
        self.session_question_api.create_all(session.id, [question.id for question in questions])
        return session

    def get_company_and_role(self, session: InterviewSessionPojo) -> tuple[CompanyPojo, JobRolePojo]:
        company = self.company_api.get_check(session.company_id)
        return company, self.job_role_api.get_check_in_company(session.role_id, session.company_id)

    def get_current_question(
        self, session_id: int, candidate_id: int
    ) -> tuple[InterviewSessionPojo, SessionQuestionPojo, QuestionPojo]:
        session = self.interview_session_api.get_check_in_progress(session_id, candidate_id)
        session_question = self.session_question_api.get_check_current(session.id)
        question = self.question_api.get_check(session_question.question_id)
        return session, session_question, question

    def submit_answer(
        self, session_id: int, candidate_id: int, question_id: int, answer_text: str | None
    ) -> InterviewSessionPojo:
        session = self.interview_session_api.get_check_in_progress(session_id, candidate_id)
        session_question = self.session_question_api.get_check_current(session.id)
        self.session_question_api.save_answer(session_question, question_id, answer_text)
        self.interview_session_api.record_progress(session, session_question.status)
        return session

    def _check_company_offers_role(self, company_id: int, role_id: int) -> None:
        self.company_api.get_check(company_id)
        self.job_role_api.get_check_in_company(role_id, company_id)

    def _pick_questions(self, session: InterviewSessionPojo) -> list[QuestionPojo]:
        return self.question_api.get_check_random_questions(
            company_id=session.company_id,
            role_id=session.role_id,
            interview_round=session.round,
            difficulty=session.difficulty,
            count=session.max_questions,
        )
