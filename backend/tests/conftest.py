import os
from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config.database import get_db_session, to_psycopg_url
from app.main import create_app
from app.pojo.base_pojo import BasePojo
from tests.support.auth_client import AuthClient
from tests.support.interview_client import InterviewClient
from tests.support.question_bank_seed import SeededQuestionBank, seed_question_bank

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
CANDIDATE_EMAIL = "candidate@example.com"


@pytest.fixture
def db_engine() -> Iterator[Engine]:
    engine = _create_test_engine()
    BasePojo.metadata.drop_all(engine)
    BasePojo.metadata.create_all(engine)
    yield engine
    BasePojo.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def session_factory(db_engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=db_engine)


@pytest.fixture
def question_bank(session_factory: sessionmaker[Session]) -> SeededQuestionBank:
    with session_factory.begin() as db_session:
        return seed_question_bank(db_session)


@pytest.fixture
def api_client(session_factory: sessionmaker[Session]) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_db_session] = _provide_db_session_from(session_factory)
    return TestClient(app)


@pytest.fixture
def auth_client(api_client: TestClient) -> AuthClient:
    return AuthClient(api_client)


@pytest.fixture
def interview_client(api_client: TestClient, auth_client: AuthClient) -> InterviewClient:
    return InterviewClient(api_client, auth_client.register_and_login(CANDIDATE_EMAIL))


@pytest.fixture
def session_form(question_bank: SeededQuestionBank) -> dict:
    return {
        "company_id": question_bank.company_id,
        "role_id": question_bank.role_id,
        "round": "TECHNICAL",
        "difficulty": "EASY",
        "duration_minutes": 15,
        "max_questions": 3,
    }


def _create_test_engine() -> Engine:
    if TEST_DATABASE_URL:
        return create_engine(to_psycopg_url(TEST_DATABASE_URL))
    return create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)


def _provide_db_session_from(session_factory: sessionmaker[Session]) -> Callable[[], Iterator[Session]]:
    def get_test_db_session() -> Iterator[Session]:
        with session_factory() as db_session:
            yield db_session

    return get_test_db_session
