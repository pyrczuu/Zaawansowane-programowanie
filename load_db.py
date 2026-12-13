import csv
from sqlalchemy import select, func, insert
from sqlalchemy.orm import Session

from models.base import Base
from models.link import Link
from models.movie import Movie
from models.rating import Rating
from models.tag import Tag
from setup_db import get_engine, DB_DIR


def load_file(name: str) -> list[list[str]]:
    with open(DB_DIR / name, "r", encoding="utf-8", newline="") as f:
        return list(csv.reader(f))[1:]


def init_db():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        if session.scalar(select(func.count()).select_from(Movie)):
            return

        session.execute(insert(Movie), [
            {"movie_id": int(r[0]), "title": r[1], "genres": r[2]}
            for r in load_file("movies.csv")
        ])
        session.execute(insert(Link), [
            {"movie_id": int(r[0]), "imdb_id": r[1] or None, "tmdb_id": r[2] or None}
            for r in load_file("links.csv")
        ])
        session.execute(insert(Rating), [
            {"user_id": int(r[0]), "movie_id": int(r[1]),
             "rating": float(r[2]), "timestamp": int(r[3])}
            for r in load_file("ratings.csv")
        ])
        session.execute(insert(Tag), [
            {"user_id": int(r[0]), "movie_id": int(r[1]),
             "tag": r[2], "timestamp": int(r[3])}
            for r in load_file("tags.csv")
        ])
        session.commit()
