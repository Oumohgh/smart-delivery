from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Query


class ReferenceFilters(BaseModel):
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=25, ge=1, le=100)
    q: str | None = Field(default=None, max_length=100)
    sort: Literal["id", "nom"] = "id"
    order: Literal["asc", "desc"] = "asc"


def reference_page(query: Query, model, filters: ReferenceFilters, search_columns):
    if filters.q and (term := filters.q.strip()):
        query = query.filter(or_(*(column.icontains(term, autoescape=True) for column in search_columns)))
    total = query.count()
    column = model.nom if filters.sort == "nom" else model.id
    order_by = column.asc() if filters.order == "asc" else column.desc()
    return query.order_by(order_by, model.id.asc()).offset(filters.skip).limit(filters.limit).all(), total
