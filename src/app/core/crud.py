from abc import ABC, abstractmethod

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .exceptions import Conflict
from .pagination import PaginatedResponse, PaginationParams


class ReferenceRepository[Model]:
    def __init__(self, db: Session, model: type[Model]):
        self.db = db
        self.model = model

    def get_by_id(self, resource_id: int, *, lock: bool = False) -> Model | None:
        return self.db.get(self.model, resource_id, with_for_update=lock, populate_existing=lock)

    def search(self, pagination: PaginationParams, columns=()) -> tuple[list[Model], int]:
        stmt = select(self.model)
        if pagination.q and columns:
            stmt = stmt.where(or_(*(column.icontains(pagination.q, autoescape=True) for column in columns)))
        count = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        order = self.model.id.desc() if pagination.sort == "desc" else self.model.id.asc()
        rows = self.db.scalars(stmt.order_by(order).offset(pagination.offset).limit(pagination.size))
        return list(rows), count

    def exists(self, condition) -> bool:
        return bool(self.db.scalar(select(select(self.model.id).where(condition).exists())))

    def create(self, model: Model) -> None:
        self.db.add(model)
        self.db.flush()

    def update(self, model: Model) -> None:
        self.db.flush()

    def delete(self, model: Model) -> None:
        self.db.delete(model)
        self.db.flush()


class ReferenceService[Create, Update, Response](ABC):
    @abstractmethod
    def create(self, data: Create) -> Response: ...

    @abstractmethod
    def get_all(self, pagination: PaginationParams) -> PaginatedResponse[Response]: ...

    @abstractmethod
    def get_by_id(self, resource_id: int) -> Response: ...

    @abstractmethod
    def update(self, resource_id: int, data: Update) -> Response: ...

    @abstractmethod
    def delete(self, resource_id: int) -> None: ...


def ensure_unique(existing, message: str, current_id: int | None = None) -> None:
    if existing is not None and existing.id != current_id:
        raise Conflict(message)
