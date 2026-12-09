from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, HttpUrl, UrlConstraints


def blank_to_none(value: object) -> object:
    if isinstance(value, str) and not value.strip():
        return None
    return value


OptionalText = Annotated[str | None, BeforeValidator(blank_to_none)]
ResumeUrl = Annotated[HttpUrl, UrlConstraints(max_length=500)]


class CandidateProfileForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    phone: OptionalText = Field(default=None, max_length=20, pattern=r"^\+?[0-9][0-9 -]{6,18}$")
    college: OptionalText = Field(default=None, max_length=200)
    graduation_year: int | None = Field(default=None, ge=1950, le=2100)
    experience_years: int = Field(default=0, ge=0, le=60)
    target_role: OptionalText = Field(default=None, max_length=120)
    skills: OptionalText = Field(default=None, max_length=2000)
    resume_url: Annotated[ResumeUrl | None, BeforeValidator(blank_to_none)] = None
