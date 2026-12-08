from pydantic import BaseModel, EmailStr, Field, field_validator

from backend.security import BCRYPT_MAX_BYTES


def _clean_email(value):
    # "A@B.com " and "a@b.com" must be the same account
    return value.strip().lower() if isinstance(value, str) else value


def _check_new_password(value: str) -> str:
    if len(value.encode()) > BCRYPT_MAX_BYTES:
        raise ValueError(f"must be at most {BCRYPT_MAX_BYTES} bytes")
    return value


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

    _email = field_validator("email", mode="before")(_clean_email)
    _password = field_validator("password")(_check_new_password)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)

    _email = field_validator("email", mode="before")(_clean_email)


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=200)
    new_password: str = Field(min_length=8)

    _password = field_validator("new_password")(_check_new_password)
