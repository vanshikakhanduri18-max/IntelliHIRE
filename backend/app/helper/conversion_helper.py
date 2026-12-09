import math

from app.model.data.auth_data import TokenData, UserData
from app.model.data.candidate_profile_data import CandidateProfileData
from app.model.data.interview_data import (
    CompanyOptionData,
    CurrentQuestionData,
    DurationOptionData,
    InterviewSessionData,
    RoleOptionData,
    SetupOptionsData,
)
from app.model.enums import Difficulty, InterviewDuration, InterviewRound, SessionStatus
from app.model.form.auth_form import RegisterForm
from app.model.form.candidate_profile_form import CandidateProfileForm
from app.model.form.interview_form import InterviewSessionForm
from app.model.form.question_bank_form import QuestionForm
from app.pojo.candidate_profile_pojo import CandidateProfilePojo
from app.pojo.company_pojo import CompanyPojo
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo
from app.pojo.session_question_pojo import SessionQuestionPojo
from app.pojo.user_pojo import UserPojo
from app.util.time_util import utc_now


def to_interview_session_pojo(candidate_id: int, form: InterviewSessionForm) -> InterviewSessionPojo:
    return InterviewSessionPojo(
        candidate_id=candidate_id,
        company_id=form.company_id,
        role_id=form.role_id,
        round=form.round,
        difficulty=form.difficulty,
        duration_minutes=form.duration_minutes.value,
        max_questions=form.max_questions,
    )


def to_interview_session_data(
    session: InterviewSessionPojo, company: CompanyPojo, role: JobRolePojo
) -> InterviewSessionData:
    return InterviewSessionData(
        id=session.id,
        status=session.status,
        company_id=session.company_id,
        company_name=company.name,
        role_id=session.role_id,
        role_title=role.title,
        round=session.round,
        difficulty=session.difficulty,
        duration_minutes=session.duration_minutes,
        max_questions=session.max_questions,
        total_questions=session.total_questions,
        answered_count=session.answered_count,
        skipped_count=session.skipped_count,
        remaining_seconds=_get_remaining_seconds(session),
        created_at=session.created_at,
        started_at=session.started_at,
        expires_at=session.expires_at,
        ended_at=session.ended_at,
    )


def to_current_question_data(
    session: InterviewSessionPojo, session_question: SessionQuestionPojo, question: QuestionPojo
) -> CurrentQuestionData:
    return CurrentQuestionData(
        session_id=session.id,
        question_id=question.id,
        position=session_question.position,
        total_questions=session.total_questions,
        question_text=question.question_text,
        topic=question.topic,
        difficulty=question.difficulty,
        remaining_seconds=_get_remaining_seconds(session),
    )


def to_setup_options_data(companies: list[CompanyPojo], roles: list[JobRolePojo]) -> SetupOptionsData:
    return SetupOptionsData(
        companies=[_to_company_option_data(company, roles) for company in companies],
        rounds=list(InterviewRound),
        difficulties=list(Difficulty),
        durations=[_to_duration_option_data(duration) for duration in InterviewDuration],
    )


def to_user_pojo(form: RegisterForm) -> UserPojo:
    return UserPojo(email=form.email, full_name=form.full_name)


def to_user_data(user: UserPojo) -> UserData:
    return UserData(id=user.id, email=user.email, full_name=user.full_name, created_at=user.created_at)


def to_token_data(access_token: str) -> TokenData:
    return TokenData(access_token=access_token)


def to_candidate_profile_pojo(user_id: int, form: CandidateProfileForm) -> CandidateProfilePojo:
    return CandidateProfilePojo(user_id=user_id, **form.model_dump(mode="json"))


def to_candidate_profile_data(profile: CandidateProfilePojo) -> CandidateProfileData:
    return CandidateProfileData(
        user_id=profile.user_id,
        phone=profile.phone,
        college=profile.college,
        graduation_year=profile.graduation_year,
        experience_years=profile.experience_years,
        target_role=profile.target_role,
        skills=profile.skills,
        resume_url=profile.resume_url,
        updated_at=profile.updated_at,
    )


def to_question_pojo(form: QuestionForm) -> QuestionPojo:
    return QuestionPojo(
        round=form.round,
        difficulty=form.difficulty,
        topic=form.topic,
        question_text=form.question_text,
        source_url=form.source_url,
    )


def _to_company_option_data(company: CompanyPojo, roles: list[JobRolePojo]) -> CompanyOptionData:
    company_roles = [RoleOptionData(id=role.id, title=role.title) for role in roles if role.company_id == company.id]
    return CompanyOptionData(id=company.id, name=company.name, roles=company_roles)


def _to_duration_option_data(duration: InterviewDuration) -> DurationOptionData:
    return DurationOptionData(minutes=duration.value, max_questions=duration.max_questions)


def _get_remaining_seconds(session: InterviewSessionPojo) -> int | None:
    if session.status != SessionStatus.IN_PROGRESS:
        return None
    return max(0, math.ceil((session.expires_at - utc_now()).total_seconds()))
