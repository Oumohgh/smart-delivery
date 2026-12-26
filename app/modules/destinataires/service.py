from abc import ABC, abstractmethod

from app.core.pagination import ReferenceFilters
from app.modules.auth.models import User
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate


class DestinataireService(ABC):
    @abstractmethod
    def create_destinataire(self, data: DestinataireCreate, user: User) -> DestinataireResponse:
        pass

    @abstractmethod
    def get_destinataires(self, filters: ReferenceFilters, user: User) -> tuple[list[DestinataireResponse], int]:
        pass

    @abstractmethod
    def get_destinataire(self, destinataire_id: int, user: User) -> DestinataireResponse:
        pass

    @abstractmethod
    def update_destinataire(self, destinataire_id: int, data: DestinataireUpdate, user: User) -> DestinataireResponse:
        pass

    @abstractmethod
    def delete_destinataire(self, destinataire_id: int, user: User) -> None:
        pass
