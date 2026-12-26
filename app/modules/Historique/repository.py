from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.Historique.models import HistoriqueLivraison
from app.modules.colis.models import Colis


class HistoriqueLivraisonRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_colis(self, colis_id: int, scope) -> list[HistoriqueLivraison]:
        return self.db.scalars(
            select(HistoriqueLivraison).join(Colis)
            .where(HistoriqueLivraison.colis_id == colis_id, scope)
            .order_by(HistoriqueLivraison.date_changement, HistoriqueLivraison.id)
        ).all()

    def get_by_id(self, historique_id: int, scope) -> HistoriqueLivraison | None:
        return self.db.scalar(
            select(HistoriqueLivraison).join(Colis)
            .where(HistoriqueLivraison.id == historique_id, scope)
        )
