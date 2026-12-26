from app.core.pagination import ReferenceFilters

from abc import ABC, abstractmethod
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse


class ZoneService(ABC):

    @abstractmethod
    def create_zone(self, data: ZoneCreate) -> ZoneResponse:
        pass

    @abstractmethod
    def get_zones(self, filters: ReferenceFilters) -> tuple[list[ZoneResponse], int]:
        pass

    @abstractmethod
    def get_zone(self, zone_id: int) -> ZoneResponse:
        pass

    @abstractmethod
    def update_zone(self, zone_id: int, data: ZoneUpdate) -> ZoneResponse:
        pass

    @abstractmethod
    def delete_zone(self, zone_id: int) -> None:
        pass