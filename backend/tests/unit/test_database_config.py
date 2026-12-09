import pytest
from sqlalchemy import text

from app.config import database
from app.config.database import get_db_session, to_psycopg_url


@pytest.mark.parametrize(
    ("database_url", "expected_url"),
    [
        ("postgresql://user:secret@db:5432/intellihire", "postgresql+psycopg://user:secret@db:5432/intellihire"),
        ("postgres://user:secret@db:5432/intellihire", "postgresql+psycopg://user:secret@db:5432/intellihire"),
        ("postgresql+psycopg://user:secret@db/intellihire", "postgresql+psycopg://user:secret@db/intellihire"),
        ("sqlite:///local.db", "sqlite:///local.db"),
    ],
)
def test_database_url_always_uses_the_installed_psycopg_driver(database_url, expected_url):
    assert to_psycopg_url(database_url) == expected_url


def test_get_db_session_ends_the_session_after_the_request(session_factory, monkeypatch):
    monkeypatch.setattr(database, "session_factory", session_factory)
    request_sessions = get_db_session()
    db_session = next(request_sessions)
    db_session.execute(text("SELECT 1"))
    assert db_session.in_transaction()

    request_sessions.close()

    assert not db_session.in_transaction()
