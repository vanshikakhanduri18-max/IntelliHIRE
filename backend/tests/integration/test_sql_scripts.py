import os
from collections.abc import Iterator
from http import HTTPStatus
from pathlib import Path

import pytest
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.config.dependencies import get_question_bank_dto
from app.config.schema import prepare_database_schema
from app.pojo.base_pojo import BasePojo
from app.script.load_questions import read_question_forms
from tests.support.auth_client import AuthClient
from tests.support.database_schema import SQL_DIRECTORY, describe_schema, run_sql_scripts
from tests.support.interview_client import InterviewClient

ALL_SCRIPTS = sorted(path.name for path in SQL_DIRECTORY.glob("*.sql"))
TABLE_SCRIPTS = ["001_question_bank_and_sessions.sql", "002_users_and_profiles.sql"]
CURATED_DATASET = Path(__file__).resolve().parents[2] / "data" / "questions.csv"

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="SQL scripts are PostgreSQL; set TEST_DATABASE_URL to run"
)


@pytest.fixture
def scripted_engine(db_engine: Engine) -> Iterator[Engine]:
    BasePojo.metadata.drop_all(db_engine)
    run_sql_scripts(db_engine, *ALL_SCRIPTS)
    yield db_engine
    with db_engine.begin() as connection:
        connection.exec_driver_sql(
            "ALTER TABLE interview_sessions DROP CONSTRAINT IF EXISTS fk_interview_sessions_candidate_id"
        )


def amazon_technical_easy_form_for_an_hour(setup_options: dict) -> dict:
    amazon = next(company for company in setup_options["companies"] if company["name"] == "Amazon")
    return {
        "company_id": amazon["id"],
        "role_id": amazon["roles"][0]["id"],
        "round": "TECHNICAL",
        "difficulty": "EASY",
        "duration_minutes": 60,
        "max_questions": 20,
    }


def load_curated_dataset(session_factory: sessionmaker[Session]) -> None:
    with session_factory() as db_session:
        get_question_bank_dto(db_session).load_questions(read_question_forms(CURATED_DATASET))


def run_full_interview(auth_client: AuthClient) -> dict:
    interview_client = InterviewClient(auth_client.api_client, auth_client.register_and_login("asha@example.com"))
    form = amazon_technical_easy_form_for_an_hour(interview_client.get_setup_options().json())
    session = interview_client.create_started_session(form)
    while session["status"] == "IN_PROGRESS":
        response = interview_client.answer_current_question(session["id"], "My answer")
        assert response.status_code == HTTPStatus.OK, response.text
        session = response.json()
    return session


def test_scripts_run_in_order_from_001_to_004():
    assert ALL_SCRIPTS == [
        "001_question_bank_and_sessions.sql",
        "002_users_and_profiles.sql",
        "003_pgvector.sql",
        "004_link_sessions_to_users.sql",
    ]


def test_sql_scripts_build_exactly_the_tables_of_the_code(db_engine):
    schema_from_code = describe_schema(db_engine, BasePojo.metadata.sorted_tables)
    BasePojo.metadata.drop_all(db_engine)

    run_sql_scripts(db_engine, *TABLE_SCRIPTS)

    assert describe_schema(db_engine, BasePojo.metadata.sorted_tables) == schema_from_code


def test_sql_scripts_can_be_run_twice(scripted_engine):
    run_sql_scripts(scripted_engine, *ALL_SCRIPTS)


def test_sql_scripts_link_every_session_to_a_user(scripted_engine):
    foreign_keys = inspect(scripted_engine).get_foreign_keys("interview_sessions")

    assert ("fk_interview_sessions_candidate_id", "users") in {
        (key["name"], key["referred_table"]) for key in foreign_keys
    }


def test_sql_scripts_reject_round_values_the_code_does_not_know(scripted_engine, session_factory):
    load_curated_dataset(session_factory)

    with pytest.raises(IntegrityError), scripted_engine.begin() as connection:
        connection.execute(text("UPDATE questions SET round = 'Technical'"))


def test_full_interview_runs_with_a_real_login_on_the_sql_scripts_and_curated_dataset(
    scripted_engine, session_factory, auth_client
):
    load_curated_dataset(session_factory)
    prepare_database_schema(scripted_engine)

    session = run_full_interview(auth_client)

    assert (session["status"], session["total_questions"], session["answered_count"]) == ("COMPLETED", 20, 20)


def test_pgvector_embedding_column_added_later_does_not_break_sessions(scripted_engine, session_factory, auth_client):
    load_curated_dataset(session_factory)
    with scripted_engine.begin() as connection:
        connection.execute(text("ALTER TABLE questions ADD COLUMN embedding vector(3)"))
    prepare_database_schema(scripted_engine)

    session = run_full_interview(auth_client)

    assert session["status"] == "COMPLETED"
