from fastapi import HTTPException
from sqlalchemy import true

from app.core.Enums import UserRole
from app.core.pagination import ReferenceFilters
from app.modules.auth.models import User
from app.modules.colis.models import Colis
from app.modules.destinataires.mapper import DestinataireMapper
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService
from app.modules.expediteurs.models import ClientExpediteur


class DestinataireServiceImpl(DestinataireService):
    def __init__(self, db):
        self.db = db
        self.repository = DestinataireRepository(db)

    def _get_destinataire_or_404(self, destinataire_id, user):
        row = self.repository.get_by_id(destinataire_id)
        if row is None or (user.role == UserRole.CLIENT and row.owner_id != self._profile(user)):
            raise HTTPException(404, "Destinataire introuvable.")
        return row

    @staticmethod
    def _profile(user):
        if user.client_expediteur_id is None:
            raise HTTPException(403, "Profil expéditeur requis.")
        return user.client_expediteur_id

    def _owner(self, owner_id, user):
        if user.role == UserRole.CLIENT:
            profile = self._profile(user)
            if owner_id not in (None, profile):
                raise HTTPException(403, "Ce profil expéditeur ne peut pas être utilisé.")
            return profile
        if owner_id is not None and self.db.get(ClientExpediteur, owner_id) is None:
            raise HTTPException(404, "Expéditeur introuvable.")
        return owner_id

    def create_destinataire(self, data: DestinataireCreate, user: User) -> DestinataireResponse:
        row = DestinataireMapper.to_model(data)
        row.owner_id = self._owner(data.owner_id, user)
        return DestinataireResponse.model_validate(self.repository.create(row))

    def get_destinataires(self, filters: ReferenceFilters, user: User):
        scope = true() if user.role == UserRole.GESTIONNAIRE else Destinataire.owner_id == self._profile(user)
        rows, total = self.repository.get_all(filters, scope)
        return [DestinataireResponse.model_validate(row) for row in rows], total

    def get_destinataire(self, destinataire_id: int, user: User) -> DestinataireResponse:
        return DestinataireResponse.model_validate(self._get_destinataire_or_404(destinataire_id, user))

    def update_destinataire(self, destinataire_id: int, data: DestinataireUpdate, user: User) -> DestinataireResponse:
        row = self._get_destinataire_or_404(destinataire_id, user)
        if "owner_id" in data.model_fields_set:
            owner_id = self._owner(data.owner_id, user)
            if owner_id != row.owner_id and self.db.query(Colis).filter_by(destinataire_id=row.id).first():
                raise HTTPException(409, "Ce destinataire est déjà lié à un colis.")
            row.owner_id = owner_id
        for field, value in data.model_dump(exclude={"owner_id"}).items():
            setattr(row, field, value)
        return DestinataireResponse.model_validate(self.repository.update(row))

    def delete_destinataire(self, destinataire_id: int, user: User) -> None:
        self.repository.delete(self._get_destinataire_or_404(destinataire_id, user))
