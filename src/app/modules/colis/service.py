from abc import ABC, abstractmethod
from typing import BinaryIO

from app.core.pagination import PaginatedResponse

from .enum import StatutColis
from .schemas import ColisCreate, ColisFiltres, ColisResponse, ColisUpdate, SuiviResponse


class ColisService(ABC):
    @abstractmethod
    def create(self, client_id: int, data: ColisCreate) -> ColisResponse: ...

    @abstractmethod
    def get_by_id(self, colis_id: int) -> ColisResponse: ...

    @abstractmethod
    def list_all(
        self, filtres: ColisFiltres, *, client_id: int | None = None, livreur_id: int | None = None,
    ) -> PaginatedResponse[ColisResponse]: ...

    @abstractmethod
    def update(self, colis_id: int, data: ColisUpdate) -> ColisResponse: ...

    @abstractmethod
    def delete(self, colis_id: int) -> None: ...

    @abstractmethod
    def assign(self, colis_id: int, livreur_id: int) -> ColisResponse: ...

    @abstractmethod
    def transition(self, colis_id: int, livreur_id: int, cible: StatutColis) -> ColisResponse: ...

    @abstractmethod
    def save_proof(self, colis_id: int, livreur_id: int, stream: BinaryIO) -> ColisResponse: ...

    @abstractmethod
    def track(self, numero_suivi: str) -> SuiviResponse: ...
