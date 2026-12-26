from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.Historique.repository import HistoriqueLivraisonRepository
from app.modules.Historique.schemas import HistoriqueLivraisonCreate, HistoriqueLivraisonResponse
from app.modules.Historique.service import HistoriqueLivraisonService
from app.modules.auth.models import User
from app.modules.colis.access import authorized_colis, colis_scope
from app.modules.colis.schemas import ColisStatusUpdate
from app.modules.colis.service_impl import ColisServiceImpl


class HistoriqueLivraisonServiceImpl(HistoriqueLivraisonService):
    def __init__(self, db: Session):
        self.repository = HistoriqueLivraisonRepository(db)
        self.colis_service = ColisServiceImpl(db)

    def create_historique(self, colis_id: int, data: HistoriqueLivraisonCreate, user: User):
        event = self.colis_service.transition_colis(
            colis_id, ColisStatusUpdate(statut=data.statut, commentaire=data.commentaire), user
        )
        return HistoriqueLivraisonResponse.model_validate(event)

    def get_historique_by_colis(self, colis_id: int, user: User) -> list[HistoriqueLivraisonResponse]:
        authorized_colis(self.colis_service.repository, colis_id, user)
        rows = self.repository.get_by_colis(colis_id, colis_scope(user))
        return [HistoriqueLivraisonResponse.model_validate(event) for event in rows]

    def get_historique(self, historique_id: int, user: User) -> HistoriqueLivraisonResponse:
        event = self.repository.get_by_id(historique_id, colis_scope(user))
        if event is None:
            raise HTTPException(404, "Événement introuvable.")
        return HistoriqueLivraisonResponse.model_validate(event)
