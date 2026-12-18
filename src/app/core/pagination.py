from typing import Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")




class PaginationParams(BaseModel):

    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)

    @property
    def offset(self):
        return (self.page - 1) * self.size


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int