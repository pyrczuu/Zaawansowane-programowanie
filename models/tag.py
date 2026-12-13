from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Tag(Base):
    __tablename__ = 'tags'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.movie_id"),
        )
    tag: Mapped[str] = mapped_column(String)
    timestamp: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Tag(user_id={self.user_id}, movie_id={self.movie_id}, tag={self.tag}, timestamp={self.timestamp})"