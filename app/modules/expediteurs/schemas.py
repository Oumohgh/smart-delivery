
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientExpediteurCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(min_length=5, max_length=20)
    adresse: str = Field(min_length=3, max_length=255)


class ClientExpediteurUpdate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(min_length=5, max_length=20)
    adresse: str = Field(min_length=3, max_length=255)


class ClientExpediteurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    adresse: str

    model_config = ConfigDict(from_attributes=True)
