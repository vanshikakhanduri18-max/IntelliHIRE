from datetime import datetime

from pydantic import BaseModel


class UserData(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime


class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"
