from pydantic import BaseModel, ConfigDict, Field

CURRENT_YEAR = 2026


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=120)
    year: int = Field(ge=1450, le=CURRENT_YEAR)
    copies: int = Field(default=1, ge=0)


class BookCreate(BookBase):
    model_config = ConfigDict(extra="forbid")


class BookUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=120)
    year: int | None = Field(default=None, ge=1450, le=CURRENT_YEAR)
    copies: int | None = Field(default=None, ge=0)


class BookRead(BookBase):
    id: int


class Page[T](BaseModel):
    items: list[T]
    total: int
    page: int
    size: int


class ErrorBody(BaseModel):
    code: str
    message: str
