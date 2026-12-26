from app.core.pagination import ReferenceFilters


from abc import ABC, abstractmethod

from app.modules.expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)


class ClientExpediteurService(ABC):

    @abstractmethod
    def create_client(
        self, data: ClientExpediteurCreate
    ) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def get_clients(self, filters: ReferenceFilters) -> tuple[list[ClientExpediteurResponse], int]:
        pass

    @abstractmethod
    def get_client(self, client_id: int) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def update_client(
        self, client_id: int, data: ClientExpediteurUpdate
    ) -> ClientExpediteurResponse:
        pass

    @abstractmethod
    def delete_client(self, client_id: int) -> None:
        pass
