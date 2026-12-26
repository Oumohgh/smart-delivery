
from pydantic import BaseModel, ConfigDict, Field


class LivreurCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    telephone: str = Field(min_length=5, max_length=20)
    vehicule: str = Field(min_length=2, max_length=100)
    zone_id: int = Field(gt=0)


class LivreurUpdate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    telephone: str = Field(min_length=5, max_length=20)
    vehicule: str = Field(min_length=2, max_length=100)
    zone_id: int = Field(gt=0)


class LivreurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    zone_id: int

    model_config = ConfigDict(from_attributes=True)
