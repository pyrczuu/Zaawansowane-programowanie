import csv
from typing import List
from pydantic import BaseModel

class Tag(BaseModel):
    user_id: int
    movie_id: int
    tag: str
    timestamp: int


def tags_to_list(path: str) -> List[Tag]:
    result: List[Tag] = []
    with open(path, "r", newline="", encoding="utf-8") as f:
        data = csv.reader(f)
        next(data, None)  # skip the header row
        for row in data:
            tag = Tag(
                user_id=int(row[0]),
                movie_id=int(row[1]),
                tag=row[2],
                timestamp=int(row[3]),
            )
            result.append(tag)

    return result