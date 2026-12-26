from app.core.pagination import ReferenceFilters

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.modules.zones.service import ZoneService
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.mapper import ZoneMapper
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneResponse


class ZoneServiceImpl(ZoneService):

    def __init__(self, db):
        self.repository = ZoneRepository(db)

    def _get_zone_or_404(self, zone_id: int):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Zone not found"
            )

        return zone

    def _check_uniqueness(
        self,
        nom: str,
        code_postal: str,
        exclude_id: int | None = None
    ):
        existing_name = self.repository.get_by_nom(nom)

        if existing_name and existing_name.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Zone name already exists"
            )

        existing_postal_code = self.repository.get_by_code_postal(
            code_postal
        )

        if existing_postal_code and existing_postal_code.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Postal code already exists"
            )

    def create_zone(self, data: ZoneCreate) -> ZoneResponse:
        self._check_uniqueness(data.nom, data.code_postal)

        zone = ZoneMapper.to_model(data)

        try:
            created_zone = self.repository.create(zone)
        except IntegrityError:
            self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Zone name or postal code already exists"
            )

        return ZoneResponse.model_validate(created_zone)

    def get_zones(self, filters: ReferenceFilters) -> tuple[list[ZoneResponse], int]:
        rows, total = self.repository.get_all(filters)
        return [ZoneResponse.model_validate(row) for row in rows], total

    def get_zone(self, zone_id: int) -> ZoneResponse:
        zone = self._get_zone_or_404(zone_id)

        return ZoneResponse.model_validate(zone)

    def update_zone(
        self,
        zone_id: int,
        data: ZoneUpdate
    ) -> ZoneResponse:

        zone = self._get_zone_or_404(zone_id)

        self._check_uniqueness(
            nom=data.nom,
            code_postal=data.code_postal,
            exclude_id=zone_id
        )

        zone.nom = data.nom
        zone.code_postal = data.code_postal

        try:
            updated_zone = self.repository.update(zone)
        except IntegrityError:
            self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Zone name or postal code already exists"
            )

        return ZoneResponse.model_validate(updated_zone)

    def delete_zone(self, zone_id: int) -> None:
        zone = self._get_zone_or_404(zone_id)

        self.repository.delete(zone)