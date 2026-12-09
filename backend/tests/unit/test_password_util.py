from app.util.password_util import hash_password, verify_password

PASSWORD = "correct-horse-battery"


def test_hash_password_never_returns_the_password_itself():
    assert PASSWORD not in hash_password(PASSWORD)


def test_hash_password_salts_every_hash():
    assert hash_password(PASSWORD) != hash_password(PASSWORD)


def test_verify_password_accepts_the_right_password_only():
    password_hash = hash_password(PASSWORD)

    assert verify_password(PASSWORD, password_hash)
    assert not verify_password("wrong-password", password_hash)
