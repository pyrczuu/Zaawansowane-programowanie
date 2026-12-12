from pydantic import BaseModel, Field, ConfigDict


class MovieBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    genres: str = Field(min_length=1, max_length=100)


class MovieCreate(MovieBase):
    movie_id: int = Field(ge=1)


class MovieUpdate(MovieBase):
    pass


class MovieOut(MovieBase):
    model_config = ConfigDict(from_attributes=True)

    movie_id: int
