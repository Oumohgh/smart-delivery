from sqlalchemy.orm import Session

from app.core.crud import ensure_unique
from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.transactions import write_transaction

from .exceptions import ZoneInUse, ZoneNotFound
from .mapper import ZoneMapper
from .models import Zone
from .repository import ZoneRepository
from .schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from .service import ZoneService


class ZoneServiceImpl(ZoneService):
    def __init__(self, repository: ZoneRepository, db: Session):
        self.repository = repository
        self.db = db

    def _get(self, zone_id: int, *, lock: bool = False) -> Zone:
        model = self.repository.get_by_id(zone_id, lock=lock)
        if model is None:
            raise ZoneNotFound()
        return model

    def create(self, data: ZoneCreate) -> ZoneResponse:
        with write_transaction(self.db, unique_conflict="Code postal déjà utilisé"):
            ensure_unique(self.repository.get_by_code_postal(data.code_postal), "Code postal déjà utilisé")
            model = ZoneMapper.to_model(data)
            self.repository.create(model)
            response = ZoneMapper.to_response(model)
        return response

    def get_all(self, pagination: PaginationParams) -> PaginatedResponse[ZoneResponse]:
        rows, total = self.repository.get_all(pagination)
        return PaginatedResponse[ZoneResponse].from_items(
            [ZoneMapper.to_response(row) for row in rows], total, pagination,
        )

    def get_by_id(self, zone_id: int) -> ZoneResponse:
        return ZoneMapper.to_response(self._get(zone_id))

    def update(self, zone_id: int, data: ZoneUpdate) -> ZoneResponse:
        with write_transaction(self.db, unique_conflict="Code postal déjà utilisé"):
            model = self._get(zone_id, lock=True)
            if data.code_postal is not None:
                existing = self.repository.get_by_code_postal(data.code_postal)
                ensure_unique(existing, "Code postal déjà utilisé", model.id)
            ZoneMapper.update_model(model, data)
            self.repository.update(model)
            response = ZoneMapper.to_response(model)
        return response

    def delete(self, zone_id: int) -> None:
        with write_transaction(self.db, foreign_key_conflict="Zone liée à des livreurs ou à des colis"):
            model = self._get(zone_id, lock=True)
            if self.repository.has_links(zone_id):
                raise ZoneInUse()
            self.repository.delete(model)
