from typing import Generic, Literal, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")




class PaginationParams(BaseModel):

    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)
    q: str | None = Field(default=None, min_length=1, max_length=100)
    sort: Literal["asc", "desc"] = "asc"

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def from_items(cls, items: list[T], total: int, params: PaginationParams):
        return cls(
            items=items, total=total, page=params.page, size=params.size,
            pages=(total + params.size - 1) // params.size,
        )
