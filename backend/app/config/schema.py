from sqlalchemy import Engine, Inspector, Table, inspect

from app.pojo.base_pojo import BasePojo
from app.pojo.candidate_profile_pojo import CandidateProfilePojo
from app.pojo.company_pojo import CompanyPojo
from app.pojo.interview_session_pojo import InterviewSessionPojo
from app.pojo.job_role_pojo import JobRolePojo
from app.pojo.question_pojo import QuestionPojo
from app.pojo.session_question_pojo import SessionQuestionPojo
from app.pojo.user_pojo import UserPojo

QUESTION_BANK_TABLES: list[Table] = [CompanyPojo.__table__, JobRolePojo.__table__, QuestionPojo.__table__]
INTERVIEW_TABLES: list[Table] = [InterviewSessionPojo.__table__, SessionQuestionPojo.__table__]
USER_TABLES: list[Table] = [UserPojo.__table__, CandidateProfilePojo.__table__]


class SchemaMismatchError(RuntimeError):
    def __init__(self, problems: list[str]):
        super().__init__("Database schema does not match the scripts in backend/sql: " + "; ".join(problems))
        self.problems = problems


def prepare_database_schema(engine: Engine) -> None:
    verify_schema(engine, QUESTION_BANK_TABLES + USER_TABLES)
    BasePojo.metadata.create_all(engine, tables=INTERVIEW_TABLES)
    verify_schema(engine, INTERVIEW_TABLES)


def verify_schema(engine: Engine, tables: list[Table]) -> None:
    inspector = inspect(engine)
    problems = [problem for table in tables for problem in _find_problems(inspector, table)]
    if problems:
        raise SchemaMismatchError(problems)


def _find_problems(inspector: Inspector, table: Table) -> list[str]:
    if not inspector.has_table(table.name):
        return [f"table '{table.name}' is missing"]
    existing_columns = {column["name"] for column in inspector.get_columns(table.name)}
    return [
        f"column '{table.name}.{column.name}' is missing"
        for column in table.columns
        if column.name not in existing_columns
    ]
