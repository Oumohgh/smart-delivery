from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict

from .enums import RoleUtilisateur


class UtilisateurCreate(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8, max_length=72)
    role: RoleUtilisateur
    id_livreur: int | None = None
    id_client_expediteur: int | None = None


class UtilisateurResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None
    id_client_expediteur: int | None