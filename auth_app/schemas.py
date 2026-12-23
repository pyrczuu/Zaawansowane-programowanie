from pydantic import BaseModel, Field, field_validator

from auth_app.users_db import Role


class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8)
    roles: list[Role] = [Role.USER]

    @field_validator("password")
    @classmethod
    def bcrypt_limit(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password can be at most 72 bytes")
        return value


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    roles: list[Role]