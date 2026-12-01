import json

from fastapi import FastAPI

from models.Link import links_to_list
from models.Movie import *
from models.Rating import ratings_to_list
from models.Tag import tags_to_list

MOVIE_PATH = "./database/movies.csv"
LINKS_PATH = "./database/links.csv"
RATINGS_PATH = "./database/ratings.csv"
TAGS_PATH = "./database/tags.csv"

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/movies")
def read_movies():
    return [ob.__dict__ for ob in movies_to_list(MOVIE_PATH)]

@app.get("/links")
def read_links():
    return [ob.__dict__ for ob in links_to_list(LINKS_PATH)]

@app.get("/ratings")
def read_ratings():
    return [ob.__dict__ for ob in ratings_to_list(RATINGS_PATH)]

@app.get("/tags")
def read_tags():
    return [ob.__dict__ for ob in tags_to_list(TAGS_PATH)]


def main():
    pass

if __name__ == "__main__":
    main()
