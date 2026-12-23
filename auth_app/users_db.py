from enum import Enum

from sqlalchemy import JSON, LargeBinary, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Role(str, Enum):
    ADMIN = "ROLE_ADMIN"
    USER = "ROLE_USER"


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password: Mapped[bytes] = mapped_column(LargeBinary, nullable=False) 
    roles: Mapped[list[str]] = mapped_column(JSON, nullable=False)