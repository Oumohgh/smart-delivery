from abc import ABC, abstractmethod
from .schemas import ZoneCreate, ZoneUpdate, ZoneResponse


class ZoneService(ABC):

    @abstractmethod
    def create(self, data: ZoneCreate) -> ZoneResponse:
        pass

    @abstractmethod
    def get_all(self) -> list[ZoneResponse]:
        pass

    @abstractmethod
    def get_by_id(self, zone_id: int) -> ZoneResponse:
        pass

    @abstractmethod
    def update(self, zone_id: int, data: ZoneUpdate) -> ZoneResponse:
        pass

    @abstractmethod
    def delete(self, zone_id: int) -> None:
        pass