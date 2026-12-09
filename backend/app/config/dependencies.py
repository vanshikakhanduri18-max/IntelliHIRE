from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.candidate_profile_api import CandidateProfileApi
from app.api.company_api import CompanyApi
from app.api.interview_session_api import InterviewSessionApi
from app.api.job_role_api import JobRoleApi
from app.api.question_api import QuestionApi
from app.api.session_question_api import SessionQuestionApi
from app.api.user_api import UserApi
from app.config.database import get_db_session
from app.dao.candidate_profile_dao import CandidateProfileDao
from app.dao.company_dao import CompanyDao
from app.dao.interview_session_dao import InterviewSessionDao
from app.dao.job_role_dao import JobRoleDao
from app.dao.question_dao import QuestionDao
from app.dao.session_question_dao import SessionQuestionDao
from app.dao.user_dao import UserDao
from app.dto.auth_dto import AuthDto
from app.dto.candidate_profile_dto import CandidateProfileDto
from app.dto.interview_dto import InterviewDto
from app.dto.question_bank_dto import QuestionBankDto
from app.flow.auth_flow import AuthFlow
from app.flow.interview_flow import InterviewFlow
from app.flow.question_bank_flow import QuestionBankFlow
from app.model.data.auth_data import UserData

BEARER_SCHEME = HTTPBearer(auto_error=False)


def get_interview_dto(db_session: Annotated[Session, Depends(get_db_session)]) -> InterviewDto:
    interview_session_api = InterviewSessionApi(InterviewSessionDao(db_session))
    interview_flow = InterviewFlow(
        company_api=CompanyApi(CompanyDao(db_session)),
        job_role_api=JobRoleApi(JobRoleDao(db_session)),
        question_api=QuestionApi(QuestionDao(db_session)),
        interview_session_api=interview_session_api,
        session_question_api=SessionQuestionApi(SessionQuestionDao(db_session)),
    )
    return InterviewDto(db_session, interview_flow, interview_session_api)


def get_auth_dto(db_session: Annotated[Session, Depends(get_db_session)]) -> AuthDto:
    user_api = UserApi(UserDao(db_session))
    auth_flow = AuthFlow(user_api, CandidateProfileApi(CandidateProfileDao(db_session)))
    return AuthDto(db_session, auth_flow, user_api)


def get_candidate_profile_dto(db_session: Annotated[Session, Depends(get_db_session)]) -> CandidateProfileDto:
    return CandidateProfileDto(db_session, CandidateProfileApi(CandidateProfileDao(db_session)))


def get_question_bank_dto(db_session: Session) -> QuestionBankDto:
    question_bank_flow = QuestionBankFlow(
        company_api=CompanyApi(CompanyDao(db_session)),
        job_role_api=JobRoleApi(JobRoleDao(db_session)),
        question_api=QuestionApi(QuestionDao(db_session)),
    )
    return QuestionBankDto(db_session, question_bank_flow)


AuthDtoDependency = Annotated[AuthDto, Depends(get_auth_dto)]
CandidateProfileDtoDependency = Annotated[CandidateProfileDto, Depends(get_candidate_profile_dto)]
InterviewDtoDependency = Annotated[InterviewDto, Depends(get_interview_dto)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(BEARER_SCHEME)], auth_dto: AuthDtoDependency
) -> UserData:
    return auth_dto.get_me(credentials.credentials if credentials else "")


CurrentUser = Annotated[UserData, Depends(get_current_user)]


def get_current_candidate_id(current_user: CurrentUser) -> int:
    return current_user.id


CandidateId = Annotated[int, Depends(get_current_candidate_id)]
