from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.core.pagination import PaginatedResponse, PaginationParams

from .dependencies import DestinataireServiceDep
from .schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
ResourceId = Annotated[int, Path(gt=0)]


@router.post("/", response_model=DestinataireResponse, status_code=status.HTTP_201_CREATED)
def create_destinataire(data: DestinataireCreate, service: DestinataireServiceDep):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[DestinataireResponse])
def list_destinataires(pagination: Annotated[PaginationParams, Query()], service: DestinataireServiceDep):
    return service.get_all(pagination)


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(destinataire_id: ResourceId, service: DestinataireServiceDep):
    return service.get_by_id(destinataire_id)


@router.patch("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(destinataire_id: ResourceId, data: DestinataireUpdate, service: DestinataireServiceDep):
    return service.update(destinataire_id, data)


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(destinataire_id: ResourceId, service: DestinataireServiceDep):
    service.delete(destinataire_id)
