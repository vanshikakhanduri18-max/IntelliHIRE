import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

DEFAULT_DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/intellihire"


def to_psycopg_url(database_url: str) -> str:
    for prefix in ("postgres://", "postgresql://"):
        if database_url.startswith(prefix):
            return "postgresql+psycopg://" + database_url.removeprefix(prefix)
    return database_url


engine = create_engine(to_psycopg_url(os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)), pool_pre_ping=True)
session_factory = sessionmaker(bind=engine)


def get_db_session() -> Iterator[Session]:
    with session_factory() as db_session:
        yield db_session
