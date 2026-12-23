from fastapi import APIRouter, Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth_app.schemas import LoginRequest, UserCreate, UserOut
from auth_app.security import (
    create_token,
    get_token_payload,
    hash_password,
    require_admin,
    verify_password,
)
from auth_app.setup_db import get_db, init_db
from auth_app.users_db import User

init_db()

app = FastAPI()

protected = APIRouter(dependencies=[Depends(get_token_payload)])


@app.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if user is None or not verify_password(data.password, user.password):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": create_token(user), "token_type": "bearer"}


@protected.post(
    "/users",
    response_model=UserOut,
    status_code=201,
    dependencies=[Depends(require_admin)],
)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    user = User(
        username=data.username,
        email=data.email,
        password=hash_password(data.password),
        roles=[role.value for role in data.roles],
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Username already exists")
    db.refresh(user)
    return user


@protected.get("/user_details")
def user_details(payload: dict = Depends(get_token_payload)):
    return {
        "user_id": payload["user_id"],
        "username": payload["sub"],
        "email": payload["email"],
        "roles": payload["roles"],
    }


app.include_router(protected)
