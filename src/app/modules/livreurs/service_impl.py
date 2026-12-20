from sqlalchemy.orm import Session

from app.core.exceptions import Conflict
from app.modules.zones.exceptions import ZoneNotFound
from app.modules.zones.repository import ZoneRepository
from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.transactions import write_transaction

from .exceptions import LivreurInUse, LivreurNotFound
from .mapper import LivreurMapper
from .models import Livreur
from .repository import LivreurRepository
from .schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from .service import LivreurService


class LivreurServiceImpl(LivreurService):
    def __init__(self, repository: LivreurRepository, db: Session, zones: ZoneRepository):
        self.repository = repository
        self.db = db
        self.zones = zones

    def _get(self, livreur_id: int, *, lock: bool = False) -> Livreur:
        model = self.repository.get_by_id(livreur_id, lock=lock)
        if model is None:
            raise LivreurNotFound()
        return model

    def create(self, data: LivreurCreate) -> LivreurResponse:
        with write_transaction(self.db):
            if self.zones.get_by_id(data.id_zone) is None:
                raise ZoneNotFound()
            model = LivreurMapper.to_model(data)
            self.repository.create(model)
            response = LivreurMapper.to_response(model)
        return response

    def get_all(self, pagination: PaginationParams) -> PaginatedResponse[LivreurResponse]:
        rows, total = self.repository.get_all(pagination)
        return PaginatedResponse[LivreurResponse].from_items(
            [LivreurMapper.to_response(row) for row in rows], total, pagination,
        )

    def get_by_id(self, livreur_id: int) -> LivreurResponse:
        return LivreurMapper.to_response(self._get(livreur_id))

    def update(self, livreur_id: int, data: LivreurUpdate) -> LivreurResponse:
        with write_transaction(self.db):
            model = self._get(livreur_id, lock=True)
            if data.id_zone is not None and data.id_zone != model.id_zone:
                if self.repository.has_pending_parcels(livreur_id):
                    raise Conflict("Un livreur avec des colis non livrés ne peut pas changer de zone")
                if self.zones.get_by_id(data.id_zone) is None:
                    raise ZoneNotFound()
            LivreurMapper.update_model(model, data)
            self.repository.update(model)
            response = LivreurMapper.to_response(model)
        return response

    def delete(self, livreur_id: int) -> None:
        with write_transaction(self.db, foreign_key_conflict="Livreur lié à des colis"):
            model = self._get(livreur_id, lock=True)
            if self.repository.has_links(livreur_id):
                raise LivreurInUse()
            self.repository.delete(model)
