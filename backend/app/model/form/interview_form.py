from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.model.enums import Difficulty, InterviewDuration, InterviewRound


class InterviewSessionForm(BaseModel):
    company_id: int = Field(gt=0)
    role_id: int = Field(gt=0)
    round: InterviewRound
    difficulty: Difficulty
    duration_minutes: InterviewDuration
    max_questions: int = Field(gt=0)

    @model_validator(mode="after")
    def check_question_limit(self) -> Self:
        allowed_questions = self.duration_minutes.max_questions
        if self.max_questions > allowed_questions:
            raise ValueError(f"A {self.duration_minutes}-minute interview allows at most {allowed_questions} questions")
        return self


class AnswerForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question_id: int = Field(gt=0)
    answer_text: str | None = Field(default=None, max_length=10_000)


class SessionHistoryForm(BaseModel):
    page_number: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
