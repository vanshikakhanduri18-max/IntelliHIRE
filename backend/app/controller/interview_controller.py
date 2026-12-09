from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Query

from app.config.dependencies import CandidateId, InterviewDtoDependency
from app.model.data.interview_data import CurrentQuestionData, InterviewSessionData, SetupOptionsData
from app.model.form.interview_form import AnswerForm, InterviewSessionForm, SessionHistoryForm

router = APIRouter(prefix="/api/interviews", tags=["Interview Sessions"])


@router.get("/setup-options")
def get_setup_options(interview_dto: InterviewDtoDependency) -> SetupOptionsData:
    return interview_dto.get_setup_options()


@router.post("", status_code=HTTPStatus.CREATED)
def create_session(
    form: InterviewSessionForm, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> InterviewSessionData:
    return interview_dto.create_session(candidate_id, form)


@router.get("")
def get_session_history(
    form: Annotated[SessionHistoryForm, Query()], candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> list[InterviewSessionData]:
    return interview_dto.get_session_history(candidate_id, form)


@router.get("/{session_id}")
def get_session(
    session_id: int, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> InterviewSessionData:
    return interview_dto.get_session(session_id, candidate_id)


@router.post("/{session_id}/start")
def start_session(
    session_id: int, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> InterviewSessionData:
    return interview_dto.start_session(session_id, candidate_id)


@router.get("/{session_id}/current-question")
def get_current_question(
    session_id: int, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> CurrentQuestionData:
    return interview_dto.get_current_question(session_id, candidate_id)


@router.post("/{session_id}/answers")
def submit_answer(
    session_id: int, form: AnswerForm, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> InterviewSessionData:
    return interview_dto.submit_answer(session_id, candidate_id, form)


@router.post("/{session_id}/end")
def end_session(
    session_id: int, candidate_id: CandidateId, interview_dto: InterviewDtoDependency
) -> InterviewSessionData:
    return interview_dto.end_session(session_id, candidate_id)
