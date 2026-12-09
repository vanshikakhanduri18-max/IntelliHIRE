from datetime import datetime

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.pojo.base_pojo import BasePojo


class CandidateProfilePojo(BasePojo):
    __tablename__ = "candidate_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    phone: Mapped[str | None] = mapped_column(String(20))
    college: Mapped[str | None] = mapped_column(String(200))
    graduation_year: Mapped[int | None]
    experience_years: Mapped[int]
    target_role: Mapped[str | None] = mapped_column(String(120))
    skills: Mapped[str | None] = mapped_column(Text)
    resume_url: Mapped[str | None] = mapped_column(String(500))
    updated_at: Mapped[datetime]
