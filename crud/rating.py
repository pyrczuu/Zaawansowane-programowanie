import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from crud.base import CRUDBase
from models.rating import Rating
from schemas.rating import RatingCreate, RatingUpdate


class CRUDRating(CRUDBase[Rating, RatingCreate, RatingUpdate]):
    def get(self, db: Session, user_id: int, movie_id: int) -> Rating | None:
        return db.get(Rating, (user_id, movie_id))

    def get_by_movie(self, db: Session, movie_id: int, skip: int = 0, limit: int = 100):
        stmt = (
            select(Rating)
            .where(Rating.movie_id == movie_id)
            .order_by(Rating.user_id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt))

    def get_by_user(self, db: Session, user_id: int, skip: int = 0, limit: int = 100):
        stmt = (
            select(Rating)
            .where(Rating.user_id == user_id)
            .order_by(Rating.movie_id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt))

    def create(self, db: Session, data: RatingCreate) -> Rating:
        return super().create(db, data, timestamp=int(time.time()))

    def update(self, db: Session, obj: Rating, data: RatingUpdate) -> Rating:
        return super().update(db, obj, data, timestamp=int(time.time()))


rating = CRUDRating(Rating)