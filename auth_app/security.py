import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from auth_app.users_db import Role, User

# production
#SECRET_KEY = os.environ["SECRET_KEY"]

# education purposes
SECRET_KEY = "super_secret_key"

ALGORITHM = "HS256"
TOKEN_TTL = timedelta(hours=1)

bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> bytes:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())


def verify_password(password: str, hashed: bytes) -> bool:
    raw = password.encode("utf-8")
    return len(raw) <= 72 and bcrypt.checkpw(raw, hashed)


def create_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user.username,
        "user_id": user.id,
        "email": user.email,
        "roles": user.roles,
        "iat": now,
        "exp": now + TOKEN_TTL,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def unauthorized(detail: str) -> HTTPException:
    return HTTPException(401, detail, headers={"WWW-Authenticate": "Bearer"})


def get_token_payload(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    if credentials is None:
        raise unauthorized("Missing bearer token")
    try:
        return jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp", "iat"]},
        )
    except jwt.ExpiredSignatureError:
        raise unauthorized("Token expired")
    except jwt.InvalidTokenError:
        raise unauthorized("Invalid token")


def require_admin(payload: dict = Depends(get_token_payload)) -> dict:
    if Role.ADMIN.value not in payload.get("roles", []):
        raise HTTPException(403, "Admin role required")
    return payload