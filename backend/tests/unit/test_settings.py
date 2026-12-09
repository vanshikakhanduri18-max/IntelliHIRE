import pytest

from app.config.settings import LOCAL_JWT_SECRET_KEY, read_jwt_secret_key


def test_production_refuses_to_start_without_a_jwt_secret_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY must be set"):
        read_jwt_secret_key()


def test_jwt_secret_key_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET_KEY", "a-production-secret-key-of-at-least-32-bytes")

    assert read_jwt_secret_key() == "a-production-secret-key-of-at-least-32-bytes"


def test_local_development_uses_the_local_secret_key(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    assert read_jwt_secret_key() == LOCAL_JWT_SECRET_KEY
