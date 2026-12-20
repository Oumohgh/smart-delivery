from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.crud import ReferenceRepository
from app.core.pagination import PaginationParams

from .models import Zone


class ZoneRepository(ReferenceRepository[Zone]):
    def __init__(self, db: Session):
        super().__init__(db, Zone)

    def get_all(self, pagination: PaginationParams) -> tuple[list[Zone], int]:
        return self.search(pagination, (Zone.nom, Zone.code_postal))

    def has_links(self, resource_id: int) -> bool:
        return self.exists((Zone.id == resource_id) & (Zone.livreurs.any() | Zone.colis.any()))

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.code_postal == code_postal))
