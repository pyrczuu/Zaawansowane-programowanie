from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from crud.link import link as crud
from schemas.link import LinkCreate, LinkOut, LinkUpdate
from setup_db import get_db

router = APIRouter(prefix="/links", tags=["links"])


@router.post("/", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
def create_link(data: LinkCreate, db: Session = Depends(get_db)):
    if crud.get(db, data.movie_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Movie already has a link")
    try:
        return crud.create(db, data)
    except IntegrityError:
        db.rollback()  # foreign key: movie doesn't exist
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown movie")


@router.get("/", response_model=list[LinkOut])
def list_links(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    return crud.get_multi(db, skip, limit)


@router.get("/{movie_id}", response_model=LinkOut)
def get_link(movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")
    return obj


@router.put("/{movie_id}", response_model=LinkOut)
def update_link(movie_id: int, data: LinkUpdate, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")
    return crud.update(db, obj, data)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, movie_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")
    crud.delete(db, obj)
