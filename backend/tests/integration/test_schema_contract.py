import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect, text

from app import main
from app.config.schema import INTERVIEW_TABLES, USER_TABLES, SchemaMismatchError, prepare_database_schema
from app.pojo.question_pojo import QuestionPojo


def drop_interview_tables(engine: Engine) -> None:
    for table in reversed(INTERVIEW_TABLES):
        table.drop(engine)


def run_sql(engine: Engine, *statements: str) -> None:
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def test_prepare_database_schema_creates_missing_interview_tables(db_engine):
    drop_interview_tables(db_engine)

    prepare_database_schema(db_engine)

    assert all(inspect(db_engine).has_table(table.name) for table in INTERVIEW_TABLES)


def test_prepare_database_schema_reports_a_missing_question_bank_table(db_engine):
    drop_interview_tables(db_engine)
    QuestionPojo.__table__.drop(db_engine)

    with pytest.raises(SchemaMismatchError, match="table 'questions' is missing"):
        prepare_database_schema(db_engine)


def test_prepare_database_schema_reports_a_missing_users_table(db_engine):
    drop_interview_tables(db_engine)
    for table in reversed(USER_TABLES):
        table.drop(db_engine)

    with pytest.raises(SchemaMismatchError, match="table 'users' is missing"):
        prepare_database_schema(db_engine)


def test_prepare_database_schema_reports_a_renamed_column(db_engine):
    run_sql(db_engine, "ALTER TABLE questions RENAME COLUMN question_text TO body")

    with pytest.raises(SchemaMismatchError, match="column 'questions.question_text' is missing"):
        prepare_database_schema(db_engine)


def test_prepare_database_schema_accepts_extra_columns_added_by_other_members(db_engine):
    run_sql(
        db_engine,
        "ALTER TABLE companies ADD COLUMN logo_url VARCHAR(500)",
        "ALTER TABLE questions ADD COLUMN created_by VARCHAR(120)",
    )

    prepare_database_schema(db_engine)


def test_backend_refuses_to_start_on_a_database_that_does_not_match_the_scripts(db_engine, monkeypatch):
    drop_interview_tables(db_engine)
    QuestionPojo.__table__.drop(db_engine)
    monkeypatch.setattr(main, "engine", db_engine)

    with pytest.raises(SchemaMismatchError), TestClient(main.create_app()):
        pass


def test_backend_start_creates_missing_interview_tables(db_engine, monkeypatch):
    drop_interview_tables(db_engine)
    monkeypatch.setattr(main, "engine", db_engine)

    with TestClient(main.create_app()):
        pass

    assert all(inspect(db_engine).has_table(table.name) for table in INTERVIEW_TABLES)
