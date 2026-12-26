from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.Enums import Statut


class HistoriqueLivraisonCreate(BaseModel):
    statut: Statut
    commentaire: str | None = Field(default=None, max_length=150)


class HistoriqueLivraisonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    statut: Statut
    date_changement: datetime
    commentaire: str | None
    colis_id: int
