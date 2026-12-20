from pydantic import ConfigDict, Field

from app.core.schemas import InputSchema, PatchSchema


class LivreurCreate(InputSchema):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=30)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int = Field(gt=0)


class LivreurUpdate(PatchSchema):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=30)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = Field(default=None, gt=0)


class LivreurResponse(LivreurCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
