from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from models.base import Base


class Movie(Base):
    __tablename__ = 'movies'
    movie_id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String)
    genres: Mapped[str] = mapped_column(String)

    def __repr__(self) -> str:
        return f"Movie(id={self.movie_id}, title={self.title}, genres={self.genres})"