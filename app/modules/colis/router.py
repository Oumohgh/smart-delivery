from typing import Annotated

from fastapi import APIRouter, Depends, File, Path, Query, Response, UploadFile

from app.core.Enums import UserRole
from app.modules.Historique.schemas import HistoriqueLivraisonResponse
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.models import User
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.proof import DOWNLOAD_EXTENSIONS, MAX_PROOF_BYTES
from app.modules.colis.schemas import (
    ColisAssignment, ColisCreate, ColisFilters, ColisPriorityUpdate, ColisResponse,
    ColisStatusUpdate, ColisUpdate, DashboardResponse, PublicTracking,
)
from app.modules.colis.service_impl import ColisServiceImpl

router = APIRouter(prefix="/colis", tags=["Colis"])
public_router = APIRouter(prefix="/suivi", tags=["Suivi public"])
Service = Annotated[ColisServiceImpl, Depends(get_colis_service)]
Actor = Annotated[User, Depends(get_current_user)]
Manager = Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE))]
Writer = Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR))]
Creator = Annotated[User, Depends(require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT))]


@router.post("/", response_model=ColisResponse, status_code=201)
def create_colis(data: ColisCreate, service: Service, user: Creator):
    return service.create_colis(data, user)


@router.get("/", response_model=list[ColisResponse])
def get_colis_list(filters: Annotated[ColisFilters, Query()], response: Response, service: Service, user: Actor):
    rows, total = service.get_colis_list(filters, user)
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/statistiques", response_model=DashboardResponse)
def get_dashboard(service: Service, _user: Manager):
    return service.dashboard()


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(colis_id: int, service: Service, user: Actor):
    return service.get_colis(colis_id, user)


@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(colis_id: int, data: ColisUpdate, service: Service, user: Writer):
    return service.update_colis(colis_id, data, user)


@router.patch("/{colis_id}/assignation", response_model=ColisResponse)
def assign_colis(colis_id: int, data: ColisAssignment, service: Service, user: Manager):
    return service.assign_colis(colis_id, data, user)


@router.patch("/{colis_id}/priorite", response_model=ColisResponse)
def set_priority(colis_id: int, data: ColisPriorityUpdate, service: Service, user: Manager):
    return service.set_priority(colis_id, data, user)


@router.patch("/{colis_id}/statut", response_model=HistoriqueLivraisonResponse)
def transition_colis(colis_id: int, data: ColisStatusUpdate, service: Service, user: Writer):
    return service.transition_colis(colis_id, data, user)


@router.post("/{colis_id}/preuve", response_model=ColisResponse, status_code=201)
def upload_proof(colis_id: int, fichier: Annotated[UploadFile, File()], service: Service, user: Writer):
    content = fichier.file.read(MAX_PROOF_BYTES + 1)
    return service.upload_proof(colis_id, fichier.filename or "", fichier.content_type, content, user)


@router.get("/{colis_id}/preuve")
def download_proof(colis_id: int, service: Service, user: Actor):
    proof = service.read_proof(colis_id, user)
    extension = DOWNLOAD_EXTENSIONS[proof.media_type]
    return Response(proof.contenu, media_type=proof.media_type, headers={
        "Content-Disposition": f'attachment; filename="preuve-{colis_id}.{extension}"',
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, no-store",
    })


@router.delete("/{colis_id}", status_code=204)
def delete_colis(colis_id: int, service: Service, user: Manager):
    service.delete_colis(colis_id, user)


@public_router.get("/{numero_suivi}", response_model=PublicTracking)
def track_colis(numero_suivi: Annotated[str, Path(max_length=100)], service: Service):
    return service.public_tracking(numero_suivi)
