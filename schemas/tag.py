from typing import Annotated

from pydantic import BaseModel, Field, ConfigDict, StringConstraints

TagText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]

class TagBase(BaseModel):
    tag: TagText


class TagCreate(TagBase):
    user_id: int = Field(gt=0)
    movie_id: int = Field(gt=0)


class TagUpdate(TagBase):
    pass

class TagOut(TagBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    movie_id: int
    timestamp: int
