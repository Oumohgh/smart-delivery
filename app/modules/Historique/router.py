from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.Enums import UserRole
from app.modules.Historique.dependencies import get_historique_service
from app.modules.Historique.schemas import HistoriqueLivraisonCreate, HistoriqueLivraisonResponse
from app.modules.Historique.service import HistoriqueLivraisonService
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User

router = APIRouter(tags=["Historique Livraison"])
Service = Annotated[HistoriqueLivraisonService, Depends(get_historique_service)]
Actor = Annotated[User, Depends(get_current_user)]
Writer = Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR))]


@router.post("/colis/{colis_id}/historique", response_model=HistoriqueLivraisonResponse, status_code=201)
def create_historique(colis_id: int, data: HistoriqueLivraisonCreate, service: Service, user: Writer):
    return service.create_historique(colis_id, data, user)


@router.get("/colis/{colis_id}/historique", response_model=list[HistoriqueLivraisonResponse])
def get_historique_by_colis(colis_id: int, service: Service, user: Actor):
    return service.get_historique_by_colis(colis_id, user)


@router.get("/historique/{historique_id}", response_model=HistoriqueLivraisonResponse)
def get_historique(historique_id: int, service: Service, user: Actor):
    return service.get_historique(historique_id, user)
