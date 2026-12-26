from abc import ABC, abstractmethod

from app.modules.Historique.schemas import HistoriqueLivraisonCreate, HistoriqueLivraisonResponse
from app.modules.auth.models import User


class HistoriqueLivraisonService(ABC):
    @abstractmethod
    def create_historique(
        self, colis_id: int, data: HistoriqueLivraisonCreate, user: User
    ) -> HistoriqueLivraisonResponse:
        pass

    @abstractmethod
    def get_historique_by_colis(self, colis_id: int, user: User) -> list[HistoriqueLivraisonResponse]:
        pass

    @abstractmethod
    def get_historique(self, historique_id: int, user: User) -> HistoriqueLivraisonResponse:
        pass
