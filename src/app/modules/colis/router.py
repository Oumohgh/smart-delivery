from typing import Annotated

from fastapi import APIRouter, File, Path, Query, UploadFile, status

from app.core.exception_handlers import ErrorResponse
from app.core.pagination import PaginatedResponse

from .dependencies import ColisServiceDep
from .schemas import (
    Affectation, ColisCreate, ColisFiltres, ColisResponse, ColisUpdate, SuiviResponse, TransitionStatut,
)

router = APIRouter(
    tags=["Colis"],
    responses={404: {"model": ErrorResponse, "description": "Ressource introuvable"}},
)
ResourceId = Annotated[int, Path(gt=0)]
Filtres = Annotated[ColisFiltres, Query()]
STATUT_CONFLICT = {409: {"model": ErrorResponse, "description": "Opération interdite à ce statut"}}
LIVREUR_ACCESS = {
    403: {"model": ErrorResponse, "description": "Livreur non assigné au colis"},
    **STATUT_CONFLICT,
}


@router.post(
    "/clients-expediteurs/{client_id}/colis",
    response_model=ColisResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_colis(client_id: ResourceId, data: ColisCreate, service: ColisServiceDep):
    return service.create(client_id, data)


@router.get("/colis/", response_model=PaginatedResponse[ColisResponse])
def list_colis(filtres: Filtres, service: ColisServiceDep):
    return service.list_all(filtres)


@router.get("/clients-expediteurs/{client_id}/colis", response_model=PaginatedResponse[ColisResponse])
def list_client_colis(client_id: ResourceId, filtres: Filtres, service: ColisServiceDep):
    return service.list_all(filtres, client_id=client_id)


@router.get("/livreurs/{livreur_id}/colis", response_model=PaginatedResponse[ColisResponse])
def list_livreur_colis(livreur_id: ResourceId, filtres: Filtres, service: ColisServiceDep):
    return service.list_all(filtres, livreur_id=livreur_id)


@router.get("/suivi/{numero_suivi}", response_model=SuiviResponse)
def suivi_public(numero_suivi: Annotated[str, Path(min_length=1, max_length=50)], service: ColisServiceDep):
    return service.track(numero_suivi)


@router.get("/colis/{colis_id}", response_model=ColisResponse)
def get_colis(colis_id: ResourceId, service: ColisServiceDep):
    return service.get_by_id(colis_id)


@router.patch("/colis/{colis_id}", response_model=ColisResponse, responses=STATUT_CONFLICT)
def update_colis(colis_id: ResourceId, data: ColisUpdate, service: ColisServiceDep):
    return service.update(colis_id, data)


@router.delete("/colis/{colis_id}", status_code=status.HTTP_204_NO_CONTENT, responses=STATUT_CONFLICT)
def delete_colis(colis_id: ResourceId, service: ColisServiceDep):
    service.delete(colis_id)


@router.patch("/colis/{colis_id}/affectation", response_model=ColisResponse, responses=STATUT_CONFLICT)
def affecter_colis(colis_id: ResourceId, data: Affectation, service: ColisServiceDep):
    return service.assign(colis_id, data.id_livreur)


@router.patch(
    "/livreurs/{livreur_id}/colis/{colis_id}/statut", response_model=ColisResponse,
    responses=LIVREUR_ACCESS,
)
def changer_statut(
    livreur_id: ResourceId, colis_id: ResourceId, data: TransitionStatut, service: ColisServiceDep,
):
    return service.transition(colis_id, livreur_id, data.statut)


@router.post(
    "/livreurs/{livreur_id}/colis/{colis_id}/preuve", response_model=ColisResponse,
    responses=LIVREUR_ACCESS,
)
def deposer_preuve(
    livreur_id: ResourceId, colis_id: ResourceId, fichier: Annotated[UploadFile, File()],
    service: ColisServiceDep,
):
    return service.save_proof(colis_id, livreur_id, fichier.file)
