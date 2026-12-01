import json

from fastapi import FastAPI
from models.Movie import *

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

def main():
    pass

if __name__ == "__main__":
    main()
