from sqlalchemy.orm import Session

from app.core.crud import ensure_unique
from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.transactions import write_transaction

from .exceptions import ClientInUse, ClientNotFound
from .mapper import ClientMapper
from .models import Client
from .repository import ClientRepository
from .schemas import ClientCreate, ClientResponse, ClientUpdate
from .service import ClientService


class ClientServiceImpl(ClientService):
    def __init__(self, repository: ClientRepository, db: Session):
        self.repository = repository
        self.db = db

    def _get(self, client_id: int, *, lock: bool = False) -> Client:
        model = self.repository.get_by_id(client_id, lock=lock)
        if model is None:
            raise ClientNotFound()
        return model

    def create(self, data: ClientCreate) -> ClientResponse:
        with write_transaction(self.db, unique_conflict="Email expéditeur déjà utilisé"):
            ensure_unique(self.repository.get_by_email(data.email), "Email expéditeur déjà utilisé")
            model = ClientMapper.to_model(data)
            self.repository.create(model)
            response = ClientMapper.to_response(model)
        return response

    def get_all(self, pagination: PaginationParams) -> PaginatedResponse[ClientResponse]:
        rows, total = self.repository.get_all(pagination)
        return PaginatedResponse[ClientResponse].from_items(
            [ClientMapper.to_response(row) for row in rows], total, pagination,
        )

    def get_by_id(self, client_id: int) -> ClientResponse:
        return ClientMapper.to_response(self._get(client_id))

    def update(self, client_id: int, data: ClientUpdate) -> ClientResponse:
        with write_transaction(self.db, unique_conflict="Email expéditeur déjà utilisé"):
            model = self._get(client_id, lock=True)
            if data.email is not None:
                existing = self.repository.get_by_email(data.email)
                ensure_unique(existing, "Email expéditeur déjà utilisé", model.id)
            ClientMapper.update_model(model, data)
            self.repository.update(model)
            response = ClientMapper.to_response(model)
        return response

    def delete(self, client_id: int) -> None:
        with write_transaction(self.db, foreign_key_conflict="Client expéditeur lié à des colis"):
            model = self._get(client_id, lock=True)
            if self.repository.has_links(client_id):
                raise ClientInUse()
            self.repository.delete(model)
