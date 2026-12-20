from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.colis.enum import StatutColis


class HistoriqueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_colis: int
    statut: StatutColis
    date_changement: datetime
    commentaire: str
