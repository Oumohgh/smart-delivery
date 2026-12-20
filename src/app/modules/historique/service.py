from abc import ABC, abstractmethod

from .schemas import HistoriqueResponse


class HistoriqueService(ABC):
    @abstractmethod
    def list_for_colis(self, colis_id: int) -> list[HistoriqueResponse]: ...
