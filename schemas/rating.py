from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field

Stars = Annotated[float, Field(ge=0.5, le=5.0, multiple_of=0.5)]


class RatingBase(BaseModel):
    rating: Stars


class RatingCreate(RatingBase):
    user_id: int = Field(ge=1)
    movie_id: int = Field(ge=1)


class RatingUpdate(RatingBase):
    pass


class RatingOut(RatingBase):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    movie_id: int
    timestamp: int