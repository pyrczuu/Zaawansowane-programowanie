import csv
from typing import List
from pydantic import BaseModel

class Movie(BaseModel):
    movie_id: int
    title: str
    genres: List[str]


def movies_to_list(path: str) -> List[Movie]:
    result: List[Movie] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        data = csv.reader(f)
        next(data, None)  # skip the header row
        for row in data:
            movie = Movie(
                movie_id=int(row[0]),
                title=row[1],
                genres=row[2].split("|"),
            )
            result.append(movie)

    return result