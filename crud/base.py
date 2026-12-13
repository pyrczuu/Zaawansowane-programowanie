from typing import Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from models.base import Base

ModelT = TypeVar("ModelT", bound=Base)
CreateT = TypeVar("CreateT", bound=BaseModel)
UpdateT = TypeVar("UpdateT", bound=BaseModel)


class CRUDBase(Generic[ModelT, CreateT, UpdateT]):
    def __init__(self, model: type[ModelT]):
        self.model = model

    def get(self, db: Session, pk) -> ModelT | None:
        # pk can be a scalar or a tuple for composite keys
        return db.get(self.model, pk)

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[ModelT]:
        stmt = (
            select(self.model)
            .order_by(*inspect(self.model).primary_key)  # stable pagination
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt))

    def create(self, db: Session, data: CreateT, **extra) -> ModelT:
        obj = self.model(**data.model_dump(), **extra)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: ModelT, data: UpdateT, **extra) -> ModelT:
        values = data.model_dump(exclude_unset=True) | extra
        for field, value in values.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, obj: ModelT) -> None:
        db.delete(obj)
        db.commit()