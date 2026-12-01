import csv
from typing import List
from pydantic import BaseModel

class Rating(BaseModel):
    user_id: int
    movie_id: int
    rating: float
    timestamp: int


def ratings_to_list(path: str) -> List[Rating]:
    result: List[Rating] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        data = csv.reader(f)
        next(data, None)  # skip the header row
        for row in data:
            rating = Rating(
                user_id=int(row[0]),
                movie_id=int(row[1]),
                rating=float(row[2]),
                timestamp=int(row[3]),
            )
            result.append(rating)

    return result