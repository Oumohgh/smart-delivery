from pydantic import ConfigDict, EmailStr, Field

from app.core.schemas import InputSchema, PatchSchema


class DestinataireCreate(InputSchema):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    telephone: str = Field(min_length=1, max_length=30)
    adresse: str = Field(min_length=1, max_length=255)


class DestinataireUpdate(PatchSchema):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=255)
    telephone: str | None = Field(default=None, min_length=1, max_length=30)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)


class DestinataireResponse(DestinataireCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
