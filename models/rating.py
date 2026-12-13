from sqlalchemy import Float, String, Integer, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped

from models.base import Base


class Rating(Base):
    __tablename__ = "ratings"

    user_id: Mapped[str] = mapped_column(String, primary_key=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.movie_id"),
        primary_key=True
    )
    rating: Mapped[float] = mapped_column(Float)
    timestamp: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Rating(user_id={self.user_id}, movie_id={self.movie_id}, rating={self.rating}, timestamp={self.timestamp})"