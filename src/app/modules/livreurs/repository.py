from sqlalchemy.orm import Session

from app.core.crud import ReferenceRepository
from app.core.pagination import PaginationParams
from app.modules.colis.enum import StatutColis
from app.modules.colis.models import Colis

from .models import Livreur


class LivreurRepository(ReferenceRepository[Livreur]):
    def __init__(self, db: Session):
        super().__init__(db, Livreur)

    def get_all(self, pagination: PaginationParams) -> tuple[list[Livreur], int]:
        return self.search(pagination, (Livreur.nom, Livreur.prenom, Livreur.telephone, Livreur.vehicule))

    def has_links(self, resource_id: int) -> bool:
        return self.exists((Livreur.id == resource_id) & (Livreur.colis.any()))

    def has_pending_parcels(self, livreur_id: int) -> bool:
        return self.exists(
            (Livreur.id == livreur_id)
            & Livreur.colis.any(Colis.statut != StatutColis.LIVRE)
        )
