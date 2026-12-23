from abc import ABC, abstractmethod

from .schemas import UtilisateurCreate, UtilisateurResponse


class UtilisateurService(ABC):

    @abstractmethod
    def create(self, data: UtilisateurCreate) -> UtilisateurResponse:
        pass

    @abstractmethod
    def get_by_id(self, utilisateur_id: int) -> UtilisateurResponse:
        pass

    @abstractmethod
    def get_all(self) -> list[UtilisateurResponse]:
        pass

    @abstractmethod
    def delete(
        self,
        utilisateur_id: int,
        current_user_id: int
    ) -> None:
        pass

    @abstractmethod
    def authenticate(self,email: str,password: str) -> UtilisateurResponse | None:
        pass