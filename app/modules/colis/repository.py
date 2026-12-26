from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.core.Enums import Priorite, Statut
from app.modules.Historique.models import HistoriqueLivraison
from app.modules.colis.models import Colis, PreuveLivraison
from app.modules.colis.schemas import ColisFilters


class ColisRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, colis: Colis, historique: HistoriqueLivraison) -> Colis:
        self.db.add(colis)
        return self.update(colis, historique)

    def get_all(self, scope, filters: ColisFilters) -> tuple[list[Colis], int]:
        query = self.db.query(Colis).filter(scope)
        if filters.q and (term := filters.q.strip()):
            query = query.filter(or_(
                Colis.NumeroSuivi.icontains(term, autoescape=True),
                Colis.Description.icontains(term, autoescape=True),
                Colis.Villedestination.icontains(term, autoescape=True),
            ))
        if filters.ville and (ville := filters.ville.strip()):
            query = query.filter(Colis.Villedestination.icontains(ville, autoescape=True))
        for column, value in (
            (Colis.Status, filters.statut),
            (Colis.Priorite, filters.priorite),
            (Colis.zone_id, filters.zone_id),
            (Colis.livreur_id, filters.livreur_id),
        ):
            if value is not None:
                query = query.filter(column == value)

        total = query.count()
        column = {
            "date": Colis.Datecreation,
            "numero_suivi": Colis.NumeroSuivi,
            "ville": func.lower(Colis.Villedestination),
            "priorite": case(*[(Colis.Priorite == rank, idx) for idx, rank in enumerate(Priorite)]),
            "statut": case(*[(Colis.Status == stage, idx) for idx, stage in enumerate(Statut)]),
        }[filters.sort]
        order = column.asc() if filters.order == "asc" else column.desc()
        rows = query.order_by(order, Colis.id.desc()).offset(filters.skip).limit(filters.limit).all()
        return rows, total

    def get_by_id(self, colis_id: int, *, scope, lock: bool = False) -> Colis | None:
        query = select(Colis).where(Colis.id == colis_id, scope)
        if lock:
            query = query.with_for_update().execution_options(populate_existing=True)
        return self.db.scalar(query)

    def get_by_numero_suivi(self, numero_suivi: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.NumeroSuivi == numero_suivi))

    def update(self, colis: Colis, historique: HistoriqueLivraison | None = None) -> Colis:
        try:
            if historique is not None:
                historique.colis = colis
                self.db.add(historique)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return colis

    def has_history(self, colis_id: int) -> bool:
        return bool(self.db.scalar(select(
            select(HistoriqueLivraison.id).where(HistoriqueLivraison.colis_id == colis_id).exists()
        )))

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.commit()

    def dashboard(self) -> tuple[dict[Statut, int], int]:
        by_status = dict(self.db.execute(select(Colis.Status, func.count()).group_by(Colis.Status)).all())
        unassigned = self.db.scalar(select(func.count()).select_from(Colis).where(
            Colis.livreur_id.is_(None), Colis.Status != Statut.LIVRE
        ))
        return by_status, unassigned

    def get_proof(self, colis_id: int) -> PreuveLivraison | None:
        return self.db.get(PreuveLivraison, colis_id)

    def save_proof(self, colis: Colis, media_type: str, content: bytes) -> Colis:
        self.db.add(PreuveLivraison(colis_id=colis.id, media_type=media_type, contenu=content))
        colis.Cheminpreuvelivraison = f"/api/colis/{colis.id}/preuve"
        return self.update(colis)
