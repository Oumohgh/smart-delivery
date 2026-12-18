from fastapi import APIRouter, Depends

from .schemas import ZoneCreate, ZoneUpdate, ZoneResponse
from .service import ZoneService
from .dependencies import get_zone_service


router = APIRouter(prefix="/zones", tags=["Zones"])


@router.post("/", response_model=ZoneResponse, status_code=201)
def create_zone(
    data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service)):
    return service.create(data)


@router.get("/", response_model=list[ZoneResponse])
def get_all_zones(
    service: ZoneService = Depends(get_zone_service)):
    return service.get_all()


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)):
    return service.get_by_id(zone_id)


@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service)):
    return service.update(zone_id, data)


@router.delete("/{zone_id}", status_code=204)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service)):
    service.delete(zone_id)