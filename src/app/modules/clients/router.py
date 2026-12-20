from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.core.pagination import PaginatedResponse, PaginationParams

from .dependencies import ClientServiceDep
from .schemas import ClientCreate, ClientResponse, ClientUpdate

router = APIRouter(prefix="/clients-expediteurs", tags=["Clients expéditeurs"])
ResourceId = Annotated[int, Path(gt=0)]


@router.post("/", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(data: ClientCreate, service: ClientServiceDep):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[ClientResponse])
def list_clients(pagination: Annotated[PaginationParams, Query()], service: ClientServiceDep):
    return service.get_all(pagination)


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: ResourceId, service: ClientServiceDep):
    return service.get_by_id(client_id)


@router.patch("/{client_id}", response_model=ClientResponse)
def update_client(client_id: ResourceId, data: ClientUpdate, service: ClientServiceDep):
    return service.update(client_id, data)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: ResourceId, service: ClientServiceDep):
    service.delete(client_id)
