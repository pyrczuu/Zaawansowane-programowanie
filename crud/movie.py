from sqlalchemy import select
from sqlalchemy.orm import Session

from crud.base import CRUDBase
from models.movie import Movie
from schemas.movie import MovieCreate, MovieUpdate


class CRUDMovie(CRUDBase[Movie, MovieCreate, MovieUpdate]):
    def search(
        self,
        db: Session,
        title: str | None = None,
        genre: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Movie]:
        stmt = select(Movie)
        if title:
            stmt = stmt.where(Movie.title.icontains(title, autoescape=True))
        if genre:
            stmt = stmt.where(
                ("|" + Movie.genres + "|").icontains(f"|{genre}|", autoescape=True)
            )
        stmt = stmt.order_by(Movie.movie_id).offset(skip).limit(limit)
        return list(db.scalars(stmt))


movie = CRUDMovie(Movie)
