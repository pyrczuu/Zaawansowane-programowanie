from sqlalchemy import ForeignKey, JSON, Float
from sqlalchemy import String
from sqlalchemy import Integer
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column


class Base(DeclarativeBase):
    pass

class Movie(Base):
    __tablename__ = 'movies'
    movie_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String)
    genres: Mapped[str] = mapped_column(String)

    def __repr__(self) -> str:
        return f"Movie(id={self.movie_id}, title={self.title}, genres={self.genres})"


class Link(Base):
    __tablename__ = 'links'
    movie_id: Mapped[int] = mapped_column(primary_key=True)
    imdb_id: Mapped[str | None] = mapped_column(String)
    tmdb_id: Mapped[str | None] = mapped_column(String)

    def __repr__(self) -> str:
        return f"Link(movie_id={self.movie_id}, imdb_id={self.imdb_id}, tmdb_id={self.tmdb_id})"


class Rating(Base):
    __tablename__ = "ratings"

    user_id: Mapped[str] = mapped_column(String, primary_key=True)
    movie_id: Mapped[int] = mapped_column(primary_key=True)
    rating: Mapped[float] = mapped_column(Float)
    timestamp: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Rating(user_id={self.user_id}, movie_id={self.movie_id}, rating={self.rating}, timestamp={self.timestamp})"


class Tag(Base):
    __tablename__ = 'tags'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(Integer)
    tag: Mapped[str] = mapped_column(String)
    timestamp: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Tag(user_id={self.user_id}, movie_id={self.movie_id}, tag={self.tag}, timestamp={self.timestamp})"

