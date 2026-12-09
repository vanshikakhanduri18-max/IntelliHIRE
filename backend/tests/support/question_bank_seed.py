from dataclasses import dataclass
from typing import TypeVar

from sqlalchemy.orm import Session

from app.model.enums import Difficulty, InterviewRound
from app.pojo.base_pojo import BasePojo
from app.pojo.company_pojo import CompanyPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo

PojoType = TypeVar("PojoType", bound=BasePojo)


@dataclass(frozen=True)
class SeededQuestionBank:
    company_id: int
    role_id: int
    other_company_id: int
    other_company_role_id: int
    question_ids: list[int]


def seed_question_bank(db_session: Session, question_count: int = 3) -> SeededQuestionBank:
    company = _insert(db_session, CompanyPojo(name="Amazon"))
    other_company = _insert(db_session, CompanyPojo(name="Google"))
    role = _insert(db_session, JobRolePojo(company_id=company.id, title="SDE-1"))
    other_company_role = _insert(db_session, JobRolePojo(company_id=other_company.id, title="SWE"))
    questions = [
        _insert(db_session, _technical_easy_question(company.id, role.id, number))
        for number in range(1, question_count + 1)
    ]
    return SeededQuestionBank(
        company_id=company.id,
        role_id=role.id,
        other_company_id=other_company.id,
        other_company_role_id=other_company_role.id,
        question_ids=[question.id for question in questions],
    )


def _insert(db_session: Session, pojo: PojoType) -> PojoType:
    db_session.add(pojo)
    db_session.flush()
    return pojo


def _technical_easy_question(company_id: int, role_id: int, number: int) -> QuestionPojo:
    return QuestionPojo(
        company_id=company_id,
        role_id=role_id,
        round=InterviewRound.TECHNICAL,
        difficulty=Difficulty.EASY,
        topic="Object Oriented Design",
        question_text=f"Technical question {number}",
    )
