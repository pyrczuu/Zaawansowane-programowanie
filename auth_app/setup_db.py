from pathlib import Path

import bcrypt
from sqlalchemy import create_engine
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from auth_app.users_db import Base, Role, User

# for educational purposes only
ADMIN_USERNAME = "admin"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin123"

DB_DIR = Path("database")
DB_DIR.mkdir(exist_ok=True)

engine = create_engine(
    f"sqlite+pysqlite:///{DB_DIR / 'users.db'}",
    connect_args={"check_same_thread": False},
    echo=False,
)


SessionLocal = sessionmaker(bind=engine)


def get_engine():
    return engine


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(User).where(User.username == ADMIN_USERNAME)):
            return
        db.add(User(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            password=bcrypt.hashpw(ADMIN_PASSWORD.encode("utf-8"), bcrypt.gensalt()),
            roles=[Role.ADMIN.value],
        ))
        db.commit()
