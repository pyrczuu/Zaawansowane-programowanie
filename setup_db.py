from pathlib import Path
from sqlalchemy import create_engine


DB_DIR = Path("database")
DB_DIR.mkdir(exist_ok=True)

engine = create_engine(
    f"sqlite+pysqlite:///{DB_DIR / 'movies.db'}",
    connect_args={"check_same_thread": False},
    echo=True,
)

def get_engine():
    return engine

