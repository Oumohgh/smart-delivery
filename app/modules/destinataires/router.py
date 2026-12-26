from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.core.Enums import UserRole
from app.core.pagination import ReferenceFilters
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
Service = Annotated[DestinataireService, Depends(get_destinataire_service)]
Actor = Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT))]


@router.post("/", response_model=DestinataireResponse, status_code=201)
def create_destinataire(data: DestinataireCreate, service: Service, user: Actor):
    return service.create_destinataire(data, user)


@router.get("/", response_model=list[DestinataireResponse])
def get_destinataires(filters: Annotated[ReferenceFilters, Query()], response: Response, service: Service, user: Actor):
    rows, total = service.get_destinataires(filters, user)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(destinataire_id: int, service: Service, user: Actor):
    return service.get_destinataire(destinataire_id, user)


@router.put("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(destinataire_id: int, data: DestinataireUpdate, service: Service, user: Actor):
    return service.update_destinataire(destinataire_id, data, user)


@router.delete("/{destinataire_id}", status_code=204)
def delete_destinataire(destinataire_id: int, service: Service, user: Actor):
    service.delete_destinataire(destinataire_id, user)
