from math import ceil
from fastapi import HTTPException

from .service import ZoneService
from .repository import ZoneRepository
from .mapper import ZoneMapper
from .schemas import ZoneCreate, ZoneUpdate, ZoneResponse

from app.core.pagination import PaginationParams, PaginatedResponse


class ZoneServiceImpl(ZoneService):

    def __init__(self, repository: ZoneRepository):
        self.repository = repository
        self.db = repository.db

    def create(self, data: ZoneCreate) -> ZoneResponse:

        existing = self.repository.get_by_code_postal(
            data.code_postal
        )

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Code postal déjà utilisé"
            )

        zone = ZoneMapper.to_model(data)

        try:
            self.repository.create(zone)

            response = ZoneMapper.to_response(zone)

            self.db.commit()

            return response

        except Exception:
            self.db.rollback()
            raise

    def get_all(
        self,
        pagination: PaginationParams,
        q: str | None = None,
        sort: str = "asc"
    ) -> PaginatedResponse[ZoneResponse]:

        zones, total = self.repository.get_all(
            pagination.page,
            pagination.size,
            q,
            sort
        )

        items = [
            ZoneMapper.to_response(zone)
            for zone in zones
        ]

        return PaginatedResponse[ZoneResponse](
            items=items,
            total=total,
            page=pagination.page,
            size=pagination.size,
            pages=ceil(total / pagination.size)
        )

    def get_by_id(self, zone_id: int) -> ZoneResponse:

        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise HTTPException(
                status_code=404,
                detail="Zone introuvable"
            )

        return ZoneMapper.to_response(zone)

    def update(
        self,
        zone_id: int,
        data: ZoneUpdate
    ) -> ZoneResponse:

        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise HTTPException(
                status_code=404,
                detail="Zone introuvable"
            )

        changes = data.model_dump(exclude_unset=True)

        if any(value is None for value in changes.values()):
            raise HTTPException(
                status_code=422,
                detail="Les champs ne peuvent pas être null"
            )

        if data.code_postal is not None:

            existing = self.repository.get_by_code_postal(
                data.code_postal
            )

            if existing and existing.id != zone_id:
                raise HTTPException(
                    status_code=409,
                    detail="Code postal déjà utilisé"
                )

        try:
            ZoneMapper.update_model(zone, data)

            self.repository.update(zone)

            response = ZoneMapper.to_response(zone)

            self.db.commit()

            return response

        except Exception:
            self.db.rollback()
            raise

    def delete(self, zone_id: int) -> None:

        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise HTTPException(
                status_code=404,
                detail="Zone introuvable"
            )

        if zone.livreurs or zone.colis:
            raise HTTPException(
                status_code=409,
                detail="Zone liée à des livreurs ou des colis"
            )

        try:
            self.repository.delete(zone)

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise