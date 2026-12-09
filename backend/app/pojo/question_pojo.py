from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.model.enums import Difficulty, InterviewRound
from app.pojo.base_pojo import BasePojo


class QuestionPojo(BasePojo):
    __tablename__ = "questions"
    __table_args__ = (Index(None, "company_id", "role_id", "round", "difficulty"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    role_id: Mapped[int] = mapped_column(ForeignKey("job_roles.id"))
    round: Mapped[InterviewRound]
    difficulty: Mapped[Difficulty]
    topic: Mapped[str] = mapped_column(String(120))
    question_text: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str | None] = mapped_column(String(500))
