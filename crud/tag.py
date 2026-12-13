import time

from sqlalchemy import select
from sqlalchemy.orm import Session

from crud.base import CRUDBase
from models.tag import Tag
from schemas.tag import TagCreate, TagUpdate


class CRUDTag(CRUDBase[Tag, TagCreate, TagUpdate]):
    def get_by_movie(self, db: Session, movie_id: int, skip: int = 0, limit: int = 100):
        stmt = (
            select(Tag)
            .where(Tag.movie_id == movie_id)
            .order_by(Tag.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt))

    def get_by_user(self, db: Session, user_id: int, skip: int = 0, limit: int = 100):
        stmt = (
            select(Tag)
            .where(Tag.user_id == user_id)
            .order_by(Tag.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt))

    def create(self, db: Session, data: TagCreate) -> Tag:
        return super().create(db, data, timestamp=int(time.time()))

    def update(self, db: Session, obj: Tag, data: TagUpdate) -> Tag:
        return super().update(db, obj, data, timestamp=int(time.time()))


tag = CRUDTag(Tag)