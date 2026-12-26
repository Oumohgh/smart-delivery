from app.core.pagination import ReferenceFilters


from abc import ABC, abstractmethod

from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)


class LivreurService(ABC):

    @abstractmethod
    def create_livreur(self,data: LivreurCreate) -> LivreurResponse:
        pass

    @abstractmethod
    def get_livreurs(self, filters: ReferenceFilters) -> tuple[list[LivreurResponse], int]:
        pass

    @abstractmethod
    def get_livreur(self, livreur_id: int) -> LivreurResponse:
        pass

    @abstractmethod
    def update_livreur(self,livreur_id: int,data: LivreurUpdate) -> LivreurResponse:
        pass

    @abstractmethod
    def delete_livreur(self, livreur_id: int) -> None:
        pass
