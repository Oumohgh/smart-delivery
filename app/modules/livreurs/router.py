from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.core.Enums import UserRole
from app.core.pagination import ReferenceFilters
from app.modules.auth.dependencies import require_roles
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.livreurs.service import LivreurService

manager_only = Depends(require_roles(UserRole.GESTIONNAIRE))
router = APIRouter(prefix="/livreurs", tags=["Livreurs"], dependencies=[manager_only])
Service = Annotated[LivreurService, Depends(get_livreur_service)]


@router.post("/", response_model=LivreurResponse, status_code=201)
def create_livreur(data: LivreurCreate, service: Service):
    return service.create_livreur(data)


@router.get("/", response_model=list[LivreurResponse])
def get_livreurs(filters: Annotated[ReferenceFilters, Query()], response: Response, service: Service):
    rows, total = service.get_livreurs(filters)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(livreur_id: int, service: Service):
    return service.get_livreur(livreur_id)


@router.put("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(livreur_id: int, data: LivreurUpdate, service: Service):
    return service.update_livreur(livreur_id, data)


@router.delete("/{livreur_id}", status_code=204)
def delete_livreur(livreur_id: int, service: Service):
    service.delete_livreur(livreur_id)
