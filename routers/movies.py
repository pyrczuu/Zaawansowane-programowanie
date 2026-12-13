from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from crud.movie import movie as crud
from schemas.movie import MovieCreate, MovieOut, MovieUpdate
from setup_db import get_db

router = APIRouter(prefix="/movies", tags=["movies"])


@router.post("/", response_model=MovieOut, status_code=status.HTTP_201_CREATED)
def create_movie(data: MovieCreate, db: Session = Depends(get_db)):
    if crud.get(db, data.movie_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Movie id already exists")
    try:
        return crud.create(db, data)
    except IntegrityError:  # concurrent insert of the same id
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Movie id already exists")


@router.get("/", response_model=list[MovieOut])
def list_movies(
    title: str | None = None,
    genre: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    return crud.search(db, title=title, genre=genre, skip=skip, limit=limit)


@router.get("/{movie_id}", response_model=MovieOut)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Movie not found")
    return obj


@router.put("/{movie_id}", response_model=MovieOut)
def update_movie(movie_id: int, data: MovieUpdate, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Movie not found")
    return crud.update(db, obj, data)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Movie not found")
    try:
        crud.delete(db, obj)
    except IntegrityError:
        db.rollback()  # links/ratings/tags still reference this movie
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Movie still has links, ratings or tags"
        )
