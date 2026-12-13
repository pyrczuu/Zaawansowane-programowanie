from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from crud.rating import rating as crud
from schemas.rating import RatingCreate, RatingOut, RatingUpdate
from setup_db import get_db

router = APIRouter(prefix="/ratings", tags=["ratings"])


@router.post("/", response_model=RatingOut, status_code=status.HTTP_201_CREATED)
def create_rating(data: RatingCreate, db: Session = Depends(get_db)):
    if crud.get(db, data.user_id, data.movie_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Rating already exists")
    try:
        return crud.create(db, data)
    except IntegrityError:
        db.rollback()  # e.g. foreign key: user or movie doesn't exist
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown user or movie")


@router.get("/", response_model=list[RatingOut])
def list_ratings(
    user_id: int | None = None,
    movie_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    if user_id is not None:
        return crud.get_by_user(db, user_id, skip, limit)
    if movie_id is not None:
        return crud.get_by_movie(db, movie_id, skip, limit)
    return crud.get_multi(db, skip, limit)


@router.get("/{user_id}/{movie_id}", response_model=RatingOut)
def get_rating(user_id: int, movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, user_id, movie_id)
    if not obj:
        raise HTTPException(404, "Rating not found")
    return obj


@router.put("/{user_id}/{movie_id}", response_model=RatingOut)
def update_rating(
    user_id: int, movie_id: int, data: RatingUpdate, db: Session = Depends(get_db)
):
    obj = crud.get(db, user_id, movie_id)
    if not obj:
        raise HTTPException(404, "Rating not found")
    return crud.update(db, obj, data)


@router.delete("/{user_id}/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(user_id: int, movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, user_id, movie_id)
    if not obj:
        raise HTTPException(404, "Rating not found")
    crud.delete(db, obj)
