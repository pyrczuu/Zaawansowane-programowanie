import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session
from load_db import init_db
from setup_db import get_engine
from tables import Movie, Link, Rating, Tag


@asynccontextmanager
async def lifespan(app: FastAPI):
  init_db()
  yield

app = FastAPI(lifespan=lifespan)

def get_all(class_type):
    with Session(get_engine()) as session:
        return session.scalars(select(class_type)).all()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.post("/movies")
def post_movie(movie: Movie):
    pass

@app.get("/movies")
def read_movies():
    return [ob.__dict__ for ob in get_all(Movie)]

@app.get("/links")
def read_links():
    return [ob.__dict__ for ob in get_all(Link)]

@app.get("/ratings")
def read_ratings():
    return [ob.__dict__ for ob in get_all(Rating)]

@app.get("/tags")
def read_tags():
    return [ob.__dict__ for ob in get_all(Tag)]


def main():
    pass

if __name__ == "__main__":
    main()
