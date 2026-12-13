from typing import Annotated

from pydantic import BaseModel, Field, ConfigDict

DigitsStr = Annotated[str, Field(pattern=r"^[0-9]+$", max_length=10)]

class LinkBase(BaseModel):
    imdb_id: DigitsStr | None = None
    tmdb_id: DigitsStr | None = None


class LinkCreate(LinkBase):
    movie_id: int = Field(ge=1)


class LinkUpdate(BaseModel):
    imdb_id: DigitsStr | None
    tmdb_id: DigitsStr | None


class LinkOut(LinkBase):
    model_config = ConfigDict(from_attributes=True)

    movie_id: int