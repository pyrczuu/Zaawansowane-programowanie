from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Link(Base):
    __tablename__ = 'links'
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.movie_id"), primary_key=True
    )
    imdb_id: Mapped[str | None] = mapped_column(String)
    tmdb_id: Mapped[str | None] = mapped_column(String)

    def __repr__(self) -> str:
        return f"Link(movie_id={self.movie_id}, imdb_id={self.imdb_id}, tmdb_id={self.tmdb_id})"