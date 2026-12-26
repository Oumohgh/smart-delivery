from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.core.Enums import UserRole
from app.core.pagination import ReferenceFilters
from app.modules.auth.dependencies import require_roles
from app.modules.expediteurs.dependencies import get_client_service
from app.modules.expediteurs.schemas import ClientExpediteurCreate, ClientExpediteurResponse, ClientExpediteurUpdate
from app.modules.expediteurs.service import ClientExpediteurService

manager_only = Depends(require_roles(UserRole.GESTIONNAIRE))
router = APIRouter(prefix="/clients", tags=["Clients"], dependencies=[manager_only])
Service = Annotated[ClientExpediteurService, Depends(get_client_service)]


@router.post("/", response_model=ClientExpediteurResponse, status_code=201)
def create_client(data: ClientExpediteurCreate, service: Service):
    return service.create_client(data)


@router.get("/", response_model=list[ClientExpediteurResponse])
def get_clients(filters: Annotated[ReferenceFilters, Query()], response: Response, service: Service):
    rows, total = service.get_clients(filters)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{client_id}", response_model=ClientExpediteurResponse)
def get_client(client_id: int, service: Service):
    return service.get_client(client_id)


@router.put("/{client_id}", response_model=ClientExpediteurResponse)
def update_client(client_id: int, data: ClientExpediteurUpdate, service: Service):
    return service.update_client(client_id, data)


@router.delete("/{client_id}", status_code=204)
def delete_client(client_id: int, service: Service):
    service.delete_client(client_id)
