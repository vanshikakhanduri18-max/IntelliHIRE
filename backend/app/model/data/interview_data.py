from datetime import datetime

from pydantic import BaseModel

from app.model.enums import Difficulty, InterviewRound, SessionStatus


class InterviewSessionData(BaseModel):
    id: int
    status: SessionStatus
    company_id: int
    company_name: str
    role_id: int
    role_title: str
    round: InterviewRound
    difficulty: Difficulty
    duration_minutes: int
    max_questions: int
    total_questions: int
    answered_count: int
    skipped_count: int
    remaining_seconds: int | None
    created_at: datetime
    started_at: datetime | None
    expires_at: datetime | None
    ended_at: datetime | None


class CurrentQuestionData(BaseModel):
    session_id: int
    question_id: int
    position: int
    total_questions: int
    question_text: str
    topic: str
    difficulty: Difficulty
    remaining_seconds: int | None


class RoleOptionData(BaseModel):
    id: int
    title: str


class CompanyOptionData(BaseModel):
    id: int
    name: str
    roles: list[RoleOptionData]


class DurationOptionData(BaseModel):
    minutes: int
    max_questions: int


class SetupOptionsData(BaseModel):
    companies: list[CompanyOptionData]
    rounds: list[InterviewRound]
    difficulties: list[Difficulty]
    durations: list[DurationOptionData]
