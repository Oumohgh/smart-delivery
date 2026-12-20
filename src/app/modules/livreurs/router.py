from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.core.pagination import PaginatedResponse, PaginationParams

from .dependencies import LivreurServiceDep
from .schemas import LivreurCreate, LivreurResponse, LivreurUpdate

router = APIRouter(prefix="/livreurs", tags=["Livreurs"])
ResourceId = Annotated[int, Path(gt=0)]


@router.post("/", response_model=LivreurResponse, status_code=status.HTTP_201_CREATED)
def create_livreur(data: LivreurCreate, service: LivreurServiceDep):
    return service.create(data)


@router.get("/", response_model=PaginatedResponse[LivreurResponse])
def list_livreurs(pagination: Annotated[PaginationParams, Query()], service: LivreurServiceDep):
    return service.get_all(pagination)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(livreur_id: ResourceId, service: LivreurServiceDep):
    return service.get_by_id(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(livreur_id: ResourceId, data: LivreurUpdate, service: LivreurServiceDep):
    return service.update(livreur_id, data)


@router.delete("/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(livreur_id: ResourceId, service: LivreurServiceDep):
    service.delete(livreur_id)
