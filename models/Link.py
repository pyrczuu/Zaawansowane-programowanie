import csv
from typing import List, Optional

from pydantic import BaseModel


class Link(BaseModel):
    movie_id: int
    imdb_id: int
    tmdb_id: Optional[int] = None


def links_to_list(path: str) -> List[Link]:
    result: List[Link] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        data = csv.reader(f)
        next(data, None)  # skip the header row
        for row in data:
            link = Link(
                movie_id=int(row[0]),
                imdb_id=int(row[1]),
                tmdb_id=int(row[2]) if row[2] else None,
            )
            result.append(link)

    return result