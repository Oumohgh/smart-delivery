from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.crud import ReferenceRepository
from app.core.pagination import PaginationParams

from .models import Client


class ClientRepository(ReferenceRepository[Client]):
    def __init__(self, db: Session):
        super().__init__(db, Client)

    def get_all(self, pagination: PaginationParams) -> tuple[list[Client], int]:
        return self.search(pagination, (Client.nom, Client.prenom, Client.email))

    def has_links(self, resource_id: int) -> bool:
        return self.exists((Client.id == resource_id) & (Client.colis.any()))

    def get_by_email(self, email: str) -> Client | None:
        return self.db.scalar(select(Client).where(Client.email == email))
