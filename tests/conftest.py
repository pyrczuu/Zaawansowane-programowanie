import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from models.base import Base
from models.link import Link
from models.movie import Movie
from models.rating import Rating
from models.tag import Tag
from setup_db import get_db

TS = 1_000_000_000


@pytest.fixture()
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_fks(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def seeded(session_factory):
    with session_factory() as s:
        s.add_all([
            Movie(movie_id=1, title="Toy Story (1995)",
                  genres="Adventure|Animation|Children|Comedy|Fantasy"),
            Movie(movie_id=2, title="Jumanji (1995)",
                  genres="Adventure|Children|Fantasy"),
            Movie(movie_id=3, title="Heat (1995)",
                  genres="Action|Crime|Thriller"),
            Movie(movie_id=4, title="Sabrina (1995)",
                  genres="Comedy|Romance"),  # film bez żadnych powiązań
        ])
        s.flush()
        s.add_all([
            Link(movie_id=1, imdb_id="0114709", tmdb_id="862"),
            Link(movie_id=2, imdb_id="0113497", tmdb_id="8844"),
        ])
        s.add_all([
            Rating(user_id=1, movie_id=1, rating=4.0, timestamp=TS),
            Rating(user_id=1, movie_id=2, rating=3.5, timestamp=TS),
            Rating(user_id=2, movie_id=1, rating=5.0, timestamp=TS),
        ])
        s.add_all([
            Tag(user_id=1, movie_id=1, tag="pixar", timestamp=TS),
            Tag(user_id=2, movie_id=1, tag="funny", timestamp=TS),
            Tag(user_id=1, movie_id=3, tag="gritty", timestamp=TS),
        ])
        s.commit()


@pytest.fixture()
def client(session_factory, seeded):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def count_rows(session_factory):
    from sqlalchemy import func, select

    def _count(model) -> int:
        with session_factory() as s:
            return s.scalar(select(func.count()).select_from(model))

    return _count


@pytest.fixture()
def fetch(session_factory):
    def _fetch(model, pk):
        with session_factory() as s:
            return s.get(model, pk)

    return _fetch
