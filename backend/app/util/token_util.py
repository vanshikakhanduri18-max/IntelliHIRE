from datetime import timedelta

import jwt

from app.config import settings
from app.util.time_util import utc_now

ALGORITHM = "HS256"


def create_access_token(user_id: int) -> str:
    expires_at = utc_now() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    claims = {"sub": str(user_id), "exp": expires_at}
    return jwt.encode(claims, settings.JWT_SECRET_KEY, algorithm=ALGORITHM)


def read_user_id(access_token: str) -> int | None:
    try:
        claims = jwt.decode(
            access_token, settings.JWT_SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]}
        )
    except jwt.InvalidTokenError:
        return None
    return int(claims["sub"])
