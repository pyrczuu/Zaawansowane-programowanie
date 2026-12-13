from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

DB_DIR = Path("database")
DB_DIR.mkdir(exist_ok=True)

engine = create_engine(
    f"sqlite+pysqlite:///{DB_DIR / 'movies.db'}",
    connect_args={"check_same_thread": False},
    echo=False,  # echo=True logs every INSERT during the CSV load
)


@event.listens_for(engine, "connect")
def enable_sqlite_fks(dbapi_conn, _):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.close()


SessionLocal = sessionmaker(bind=engine)


def get_engine():
    return engine


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()