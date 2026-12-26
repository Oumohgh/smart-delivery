from app.core.pagination import ReferenceFilters


from fastapi import HTTPException, status

from app.modules.expediteurs.service import ClientExpediteurService
from app.modules.expediteurs.repository import ClientExpediteurRepository
from app.modules.expediteurs.mapper import ClientExpediteurMapper
from app.modules.expediteurs.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurUpdate,
    ClientExpediteurResponse
)


class ClientExpediteurServiceImpl(ClientExpediteurService):

    def __init__(self, db):
        self.repository = ClientExpediteurRepository(db)

    def _get_client_or_404(self, client_id: int):
        client = self.repository.get_by_id(client_id)

        if client is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Client expediteur not found"
            )

        return client

    def _check_email_unique(self, email: str, current_id: int | None = None):
        existing_client = self.repository.get_by_email(email)

        if existing_client and existing_client.id != current_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This email is already used by another client"
            )

    def create_client(
        self, data: ClientExpediteurCreate
    ) -> ClientExpediteurResponse:

        self._check_email_unique(data.email)

        client = ClientExpediteurMapper.to_model(data)
        created_client = self.repository.create(client)

        return ClientExpediteurResponse.model_validate(created_client)

    def get_clients(self, filters: ReferenceFilters) -> tuple[list[ClientExpediteurResponse], int]:
        rows, total = self.repository.get_all(filters)
        return [ClientExpediteurResponse.model_validate(row) for row in rows], total

    def get_client(self, client_id: int) -> ClientExpediteurResponse:

        client = self._get_client_or_404(client_id)

        return ClientExpediteurResponse.model_validate(client)

    def update_client(
        self,
        client_id: int,
        data: ClientExpediteurUpdate
    ) -> ClientExpediteurResponse:

        client = self._get_client_or_404(client_id)

        self._check_email_unique(data.email, current_id=client_id)

        client.nom = data.nom
        client.prenom = data.prenom
        client.email = data.email
        client.telephone = data.telephone
        client.adresse = data.adresse

        updated_client = self.repository.update(client)

        return ClientExpediteurResponse.model_validate(updated_client)

    def delete_client(self, client_id: int) -> None:

        client = self._get_client_or_404(client_id)

        self.repository.delete(client)
