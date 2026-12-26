from app.core.pagination import ReferenceFilters


from sqlalchemy import select

from app.core.Enums import Statut
from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur

from fastapi import HTTPException, status

from app.modules.livreurs.service import LivreurService
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.mapper import LivreurMapper
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurUpdate,
    LivreurResponse
)
from app.modules.zones.repository import ZoneRepository


class LivreurServiceImpl(LivreurService):

    def __init__(self, db):
        self.db = db
        self.repository = LivreurRepository(db)
        self.zone_repository = ZoneRepository(db)

    def _get_livreur_or_404(self, livreur_id: int):
        livreur = self.repository.get_by_id(livreur_id)

        if livreur is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Livreur not found"
            )

        return livreur

    def _check_zone_exists(self, zone_id: int):
        zone = self.zone_repository.get_by_id(zone_id)

        if zone is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Zone not found"
            )

    def create_livreur(
        self,
        data: LivreurCreate
    ) -> LivreurResponse:

        self._check_zone_exists(data.zone_id)

        livreur = LivreurMapper.to_model(data)

        created_livreur = self.repository.create(livreur)

        return LivreurResponse.model_validate(created_livreur)

    def get_livreurs(self, filters: ReferenceFilters) -> tuple[list[LivreurResponse], int]:
        rows, total = self.repository.get_all(filters)
        return [LivreurResponse.model_validate(row) for row in rows], total

    def get_livreur(
        self,
        livreur_id: int
    ) -> LivreurResponse:

        livreur = self._get_livreur_or_404(livreur_id)

        return LivreurResponse.model_validate(livreur)

    def update_livreur(
        self,
        livreur_id: int,
        data: LivreurUpdate
    ) -> LivreurResponse:

        livreur = self.db.scalar(select(Livreur).where(Livreur.id == livreur_id).with_for_update())
        if livreur is None:
            raise HTTPException(404, "Livreur introuvable.")
        self._check_zone_exists(data.zone_id)
        if livreur.zone_id != data.zone_id and self.db.scalar(
            select(Colis.id).where(Colis.livreur_id == livreur_id, Colis.Status != Statut.LIVRE).limit(1)
        ) is not None:
            raise HTTPException(409, "Réaffectez les colis actifs avant de changer la zone du livreur.")

        livreur.nom = data.nom
        livreur.prenom = data.prenom
        livreur.telephone = data.telephone
        livreur.vehicule = data.vehicule
        livreur.zone_id = data.zone_id

        updated_livreur = self.repository.update(livreur)

        return LivreurResponse.model_validate(updated_livreur)

    def delete_livreur(self, livreur_id: int) -> None:

        livreur = self._get_livreur_or_404(livreur_id)

        self.repository.delete(livreur)
