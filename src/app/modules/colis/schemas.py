from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.core.pagination import PaginationParams
from app.core.schemas import InputSchema, PatchSchema

from .enum import PrioriteColis, StatutColis

Poids = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]


class ColisCreate(InputSchema):
    description: str = Field(min_length=1)
    poids: Poids
    ville_destination: str = Field(min_length=1, max_length=100)
    id_destinataire: int = Field(gt=0)
    id_zone: int = Field(gt=0)
    priorite: PrioriteColis = PrioriteColis.NORMALE


class ColisUpdate(PatchSchema):
    description: str | None = Field(default=None, min_length=1)
    poids: Poids | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_destinataire: int | None = Field(default=None, gt=0)
    id_zone: int | None = Field(default=None, gt=0)
    priorite: PrioriteColis | None = None


class Affectation(InputSchema):
    id_livreur: int = Field(gt=0)


class TransitionStatut(InputSchema):
    statut: StatutColis


class ColisFiltres(PaginationParams):
    statut: StatutColis | None = None
    id_zone: int | None = Field(default=None, gt=0)
    ville: str | None = Field(default=None, min_length=1, max_length=100)
    priorite: PrioriteColis | None = None
    id_livreur: int | None = Field(default=None, gt=0)


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero_suivi: str
    description: str
    poids: Decimal
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    id_client: int
    id_destinataire: int
    id_zone: int
    id_livreur: int | None
    preuve_deposee: bool


class EtapeSuivi(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    statut: StatutColis
    date_changement: datetime


class SuiviResponse(BaseModel):
    numero_suivi: str
    statut: StatutColis
    ville_destination: str
    date_creation: datetime
    historique: list[EtapeSuivi]
