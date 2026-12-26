from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_serializer

from app.core.Enums import Priorite, Statut


class ColisCreate(BaseModel):
    numero_suivi: str | None = Field(default=None, min_length=3, max_length=100)
    description: str = Field(min_length=3, max_length=150)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    status: Statut = Statut.CREE
    priorite: Priorite = Priorite.NORMALE
    ville_destination: str = Field(min_length=2, max_length=100)
    chemin_preuve_livraison: str | None = None
    client_expediteur_id: int | None = Field(default=None, gt=0)
    destinataire_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)
    livreur_id: int | None = Field(default=None, gt=0)


class ColisUpdate(BaseModel):
    description: str = Field(min_length=3, max_length=150)
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    statut: Statut
    priorite: Priorite
    ville_destination: str = Field(min_length=2, max_length=100)
    chemin_preuve_livraison: str | None = None
    client_expediteur_id: int = Field(gt=0)
    destinataire_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)
    livreur_id: int | None = Field(default=None, gt=0)


class ColisStatusUpdate(BaseModel):
    statut: Statut
    commentaire: str | None = Field(default=None, max_length=150)


class ColisAssignment(BaseModel):
    livreur_id: int | None = Field(gt=0)


class ColisPriorityUpdate(BaseModel):
    priorite: Priorite


class ColisFilters(BaseModel):
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=25, ge=1, le=100)
    q: str | None = Field(default=None, max_length=100)
    statut: Statut | None = None
    priorite: Priorite | None = None
    ville: str | None = Field(default=None, max_length=100)
    zone_id: int | None = Field(default=None, gt=0)
    livreur_id: int | None = Field(default=None, gt=0)
    sort: Literal["date", "numero_suivi", "ville", "priorite", "statut"] = "date"
    order: Literal["asc", "desc"] = "desc"


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    NumeroSuivi: str
    Description: str | None
    poids: Decimal
    Status: Statut
    Priorite: Priorite
    Villedestination: str
    Datecreation: datetime
    Cheminpreuvelivraison: str | None
    expediteur_id: int
    destinataire_id: int | None
    zone_id: int
    livreur_id: int | None

    @field_serializer("Cheminpreuvelivraison")
    def serialize_proof(self, value: str | None) -> str | None:
        path = f"/api/colis/{self.id}/preuve"
        return path if value == path else None


class DashboardResponse(BaseModel):
    total: int
    a_affecter: int
    par_statut: dict[Statut, int]


class TrackingEvent(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    statut: Statut
    date_changement: datetime


class PublicTracking(BaseModel):
    numero_suivi: str
    statut: Statut
    historique: list[TrackingEvent]
