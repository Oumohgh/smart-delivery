from sqlalchemy.orm import Session

from app.core.crud import ReferenceRepository
from app.core.pagination import PaginationParams

from .models import Destinataire


class DestinataireRepository(ReferenceRepository[Destinataire]):
    def __init__(self, db: Session):
        super().__init__(db, Destinataire)

    def get_all(self, pagination: PaginationParams) -> tuple[list[Destinataire], int]:
        return self.search(pagination, (Destinataire.nom, Destinataire.prenom, Destinataire.email))

    def has_links(self, resource_id: int) -> bool:
        return self.exists((Destinataire.id == resource_id) & (Destinataire.colis.any()))
