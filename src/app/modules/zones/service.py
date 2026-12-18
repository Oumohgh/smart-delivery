from abc import ABC, abstractmethod

from .schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from app.core.pagination import PaginationParams, PaginatedResponse


class ZoneService(ABC):

    @abstractmethod
    def create(self, data: ZoneCreate) -> ZoneResponse:
        pass

    @abstractmethod
    def get_all(
        self,
        pagination: PaginationParams,
        q: str | None = None,
        sort: str = "asc"
    ) -> PaginatedResponse[ZoneResponse]:
        pass

    @abstractmethod
    def get_by_id(self, zone_id: int) -> ZoneResponse:
        pass

    @abstractmethod
    def update(
        self,
        zone_id: int,
        data: ZoneUpdate
    ) -> ZoneResponse:
        pass

    @abstractmethod
    def delete(self, zone_id: int) -> None:
        pass