from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.crud import ReferenceRepository

from .models import Colis
from .schemas import ColisFiltres


class ColisRepository(ReferenceRepository[Colis]):
    def __init__(self, db: Session):
        super().__init__(db, Colis)

    def get_by_tracking(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero_suivi))

    def get_all(
        self,
        filtres: ColisFiltres,
        *,
        client_id: int | None = None,
        livreur_id: int | None = None,
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis)
        for column, value in (
            (Colis.id_client, client_id),
            (Colis.id_livreur, livreur_id),
            (Colis.id_livreur, filtres.id_livreur),
            (Colis.id_zone, filtres.id_zone),
            (Colis.priorite, filtres.priorite),
            (Colis.statut, filtres.statut),
        ):
            if value is not None:
                stmt = stmt.where(column == value)
        if filtres.ville is not None:
            stmt = stmt.where(func.lower(Colis.ville_destination) == filtres.ville.lower())
        if filtres.q is not None:
            stmt = stmt.where(or_(
                Colis.numero_suivi.icontains(filtres.q, autoescape=True),
                Colis.description.icontains(filtres.q, autoescape=True),
                Colis.ville_destination.icontains(filtres.q, autoescape=True),
            ))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        if filtres.sort == "desc":
            stmt = stmt.order_by(Colis.date_creation.desc(), Colis.id.desc())
        else:
            stmt = stmt.order_by(Colis.date_creation.asc(), Colis.id.asc())
        rows = self.db.scalars(stmt.offset(filtres.offset).limit(filtres.size))
        return list(rows), total
