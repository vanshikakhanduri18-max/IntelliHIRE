from pydantic import BaseModel, ConfigDict, Field

from app.model.enums import Difficulty, InterviewRound


class QuestionForm(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    round: InterviewRound
    difficulty: Difficulty
    topic: str = Field(min_length=1, max_length=120)
    question_text: str = Field(min_length=1)
    source_url: str | None = Field(default=None, max_length=500)
