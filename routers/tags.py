from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from crud.movie import movie as movie_crud
from crud.tag import tag as crud
from schemas.tag import TagCreate, TagOut, TagUpdate
from setup_db import get_db

router = APIRouter(prefix="/tags", tags=["tags"])


@router.post("/", response_model=TagOut, status_code=status.HTTP_201_CREATED)
def create_tag(data: TagCreate, db: Session = Depends(get_db)):
    if not movie_crud.get(db, data.movie_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Unknown movie")
    try:
        return crud.create(db, data)
    except IntegrityError:
        db.rollback()  # unique (user_id, movie_id, tag), if you added it
        raise HTTPException(status.HTTP_409_CONFLICT, "Tag already exists")


@router.get("/", response_model=list[TagOut])
def list_tags(
    user_id: int | None = None,
    movie_id: int | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    if user_id is not None:
        return crud.get_by_user(db, user_id, skip, limit)
    if movie_id is not None:
        return crud.get_by_movie(db, movie_id, skip, limit)
    return crud.get_multi(db, skip, limit)


@router.get("/{tag_id}", response_model=TagOut)
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, tag_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tag not found")
    return obj


@router.put("/{tag_id}", response_model=TagOut)
def update_tag(tag_id: int, data: TagUpdate, db: Session = Depends(get_db)):
    obj = crud.get(db, tag_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tag not found")
    try:
        return crud.update(db, obj, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Tag already exists")


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    obj = crud.get(db, tag_id)
    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tag not found")
    crud.delete(db, obj)