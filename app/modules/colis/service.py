from abc import ABC, abstractmethod

from app.modules.auth.models import User
from app.modules.colis.schemas import ColisCreate, ColisFilters, ColisResponse, ColisUpdate


class ColisService(ABC):
    @abstractmethod
    def create_colis(self, data: ColisCreate, user: User) -> ColisResponse:
        pass

    @abstractmethod
    def get_colis_list(self, filters: ColisFilters, user: User) -> tuple[list[ColisResponse], int]:
        pass

    @abstractmethod
    def get_colis(self, colis_id: int, user: User) -> ColisResponse:
        pass

    @abstractmethod
    def update_colis(self, colis_id: int, data: ColisUpdate, user: User) -> ColisResponse:
        pass

    @abstractmethod
    def delete_colis(self, colis_id: int, user: User) -> None:
        pass
