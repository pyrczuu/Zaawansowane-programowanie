from pydantic import BaseModel, Field, ConfigDict


class TagBase(BaseModel):
    tag: str = Field(min_length=1)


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
