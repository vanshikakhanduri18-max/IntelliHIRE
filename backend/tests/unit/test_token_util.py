import jwt
import pytest

from app.config import settings
from app.util.token_util import ALGORITHM, create_access_token, read_user_id

USER_ID = 7
OTHER_SECRET_KEY = "another-secret-key-of-at-least-32-bytes"


def test_read_user_id_returns_the_user_the_token_was_created_for():
    assert read_user_id(create_access_token(USER_ID)) == USER_ID


def test_read_user_id_rejects_an_expired_token(monkeypatch):
    monkeypatch.setattr(settings, "JWT_EXPIRE_MINUTES", -1)

    assert read_user_id(create_access_token(USER_ID)) is None


def test_read_user_id_rejects_a_tampered_token():
    header, _, signature = create_access_token(USER_ID).split(".")
    forged_payload = jwt.encode({"sub": "1", "exp": 9_999_999_999}, OTHER_SECRET_KEY, algorithm=ALGORITHM).split(".")[1]

    assert read_user_id(f"{header}.{forged_payload}.{signature}") is None


def test_read_user_id_rejects_a_token_signed_with_another_secret():
    token = jwt.encode({"sub": str(USER_ID), "exp": 9_999_999_999}, OTHER_SECRET_KEY, algorithm=ALGORITHM)

    assert read_user_id(token) is None


def test_read_user_id_rejects_a_token_without_expiry():
    token = jwt.encode({"sub": str(USER_ID)}, settings.JWT_SECRET_KEY, algorithm=ALGORITHM)

    assert read_user_id(token) is None


@pytest.mark.parametrize("access_token", ["", "not-a-token", "a.b.c"])
def test_read_user_id_rejects_malformed_tokens(access_token):
    assert read_user_id(access_token) is None
