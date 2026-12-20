from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.core.pagination import PaginatedResponse, PaginationParams

from .dependencies import ZoneServiceDep
from .schemas import ZoneCreate, ZoneResponse, ZoneUpdate

router = APIRouter(prefix="/zones", tags=["Zones"])
ResourceId = Annotated[int, Path(gt=0)]


@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneServiceDep):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[ZoneResponse])
def list_zones(pagination: Annotated[PaginationParams, Query()], service: ZoneServiceDep):
    return service.get_all(pagination)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: ResourceId, service: ZoneServiceDep):
    return service.get_by_id(zone_id)


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(zone_id: ResourceId, data: ZoneUpdate, service: ZoneServiceDep):
    return service.update(zone_id, data)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: ResourceId, service: ZoneServiceDep):
    service.delete(zone_id)
