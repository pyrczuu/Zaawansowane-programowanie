from typing import Annotated

from pydantic import BaseModel, Field, ConfigDict

DigitsStr = Annotated[str, Field(pattern=r"^[0-9]+$", max_length=10)]

class LinkBase(BaseModel):
    movie_id: int = Field(ge=1)
    imdb_id: str = DigitsStr | None
    tmdb_id: str = DigitsStr | None


class LinkCreate(LinkBase):
    movie_id: int = Field(ge=1)


class LinkUpdate(LinkBase):
    pass


class LinkOut(LinkBase):
    model_config = ConfigDict(from_attributes=True)

    movie_id: int