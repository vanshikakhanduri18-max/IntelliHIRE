from datetime import datetime

from pydantic import BaseModel


class CandidateProfileData(BaseModel):
    user_id: int
    phone: str | None
    college: str | None
    graduation_year: int | None
    experience_years: int
    target_role: str | None
    skills: str | None
    resume_url: str | None
    updated_at: datetime
