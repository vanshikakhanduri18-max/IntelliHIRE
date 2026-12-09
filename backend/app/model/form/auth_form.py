from typing import Annotated

from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints

LowerCaseEmail = Annotated[EmailStr, AfterValidator(str.lower)]


class RegisterForm(BaseModel):
    email: LowerCaseEmail
    password: str = Field(min_length=8, max_length=128)
    full_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class LoginForm(BaseModel):
    email: LowerCaseEmail
    password: str = Field(min_length=1, max_length=128)
