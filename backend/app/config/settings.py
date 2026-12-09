import os

LOCAL_JWT_SECRET_KEY = "local-development-only-secret-change-me-in-production"


def read_jwt_secret_key() -> str:
    secret_key = os.getenv("JWT_SECRET_KEY")
    if not secret_key and os.getenv("APP_ENV") == "production":
        raise RuntimeError("JWT_SECRET_KEY must be set when APP_ENV is production")
    return secret_key or LOCAL_JWT_SECRET_KEY


JWT_SECRET_KEY = read_jwt_secret_key()
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
