from sqlalchemy.orm import Session

from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.transactions import write_transaction

from .exceptions import DestinataireInUse, DestinataireNotFound
from .mapper import DestinataireMapper
from .models import Destinataire
from .repository import DestinataireRepository
from .schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate
from .service import DestinataireService


class DestinataireServiceImpl(DestinataireService):
    def __init__(self, repository: DestinataireRepository, db: Session):
        self.repository = repository
        self.db = db

    def _get(self, destinataire_id: int, *, lock: bool = False) -> Destinataire:
        model = self.repository.get_by_id(destinataire_id, lock=lock)
        if model is None:
            raise DestinataireNotFound()
        return model

    def create(self, data: DestinataireCreate) -> DestinataireResponse:
        with write_transaction(self.db):
            model = DestinataireMapper.to_model(data)
            self.repository.create(model)
            response = DestinataireMapper.to_response(model)
        return response

    def get_all(self, pagination: PaginationParams) -> PaginatedResponse[DestinataireResponse]:
        rows, total = self.repository.get_all(pagination)
        return PaginatedResponse[DestinataireResponse].from_items(
            [DestinataireMapper.to_response(row) for row in rows], total, pagination,
        )

    def get_by_id(self, destinataire_id: int) -> DestinataireResponse:
        return DestinataireMapper.to_response(self._get(destinataire_id))

    def update(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireResponse:
        with write_transaction(self.db):
            model = self._get(destinataire_id, lock=True)
            DestinataireMapper.update_model(model, data)
            self.repository.update(model)
            response = DestinataireMapper.to_response(model)
        return response

    def delete(self, destinataire_id: int) -> None:
        with write_transaction(self.db, foreign_key_conflict="Destinataire lié à des colis"):
            model = self._get(destinataire_id, lock=True)
            if self.repository.has_links(destinataire_id):
                raise DestinataireInUse()
            self.repository.delete(model)
