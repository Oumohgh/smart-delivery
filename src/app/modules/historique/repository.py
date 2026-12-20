from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.enum import StatutColis

from .models import HistoriqueLivraison


class HistoriqueRepository:
    def __init__(self, db: Session):
        self.db = db

    def append(self, colis_id: int, statut: StatutColis, commentaire: str) -> None:
        event = HistoriqueLivraison(id_colis=colis_id, statut=statut, commentaire=commentaire)
        self.db.add(event)
        self.db.flush()

    def list_for_colis(self, colis_id: int) -> list[HistoriqueLivraison]:
        stmt = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == colis_id)
            .order_by(HistoriqueLivraison.id)
        )
        return list(self.db.scalars(stmt))
