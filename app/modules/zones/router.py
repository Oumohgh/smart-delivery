from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.core.Enums import UserRole
from app.core.pagination import ReferenceFilters
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService

manager_only = Depends(require_roles(UserRole.GESTIONNAIRE))
router = APIRouter(prefix="/zones", tags=["Zones"], dependencies=[Depends(get_current_user)])
Service = Annotated[ZoneService, Depends(get_zone_service)]


@router.post("/", response_model=ZoneResponse, status_code=201, dependencies=[manager_only])
def create_zone(data: ZoneCreate, service: Service):
    return service.create_zone(data)


@router.get("/", response_model=list[ZoneResponse])
def get_zones(filters: Annotated[ReferenceFilters, Query()], response: Response, service: Service):
    rows, total = service.get_zones(filters)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, service: Service):
    return service.get_zone(zone_id)


@router.put("/{zone_id}", response_model=ZoneResponse, dependencies=[manager_only])
def update_zone(zone_id: int, data: ZoneUpdate, service: Service):
    return service.update_zone(zone_id, data)


@router.delete("/{zone_id}", status_code=204, dependencies=[manager_only])
def delete_zone(zone_id: int, service: Service):
    service.delete_zone(zone_id)
