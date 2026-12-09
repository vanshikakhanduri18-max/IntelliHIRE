from datetime import datetime

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.model.enums import Difficulty, InterviewRound, SessionStatus
from app.pojo.base_pojo import BasePojo


class InterviewSessionPojo(BasePojo):
    __tablename__ = "interview_sessions"
    __table_args__ = (Index(None, "candidate_id", "created_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int]
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    role_id: Mapped[int] = mapped_column(ForeignKey("job_roles.id"))
    round: Mapped[InterviewRound]
    difficulty: Mapped[Difficulty]
    duration_minutes: Mapped[int]
    max_questions: Mapped[int]
    total_questions: Mapped[int]
    answered_count: Mapped[int]
    skipped_count: Mapped[int]
    status: Mapped[SessionStatus]
    created_at: Mapped[datetime]
    started_at: Mapped[datetime | None]
    expires_at: Mapped[datetime | None]
    ended_at: Mapped[datetime | None]
