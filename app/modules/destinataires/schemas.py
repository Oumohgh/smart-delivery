from pydantic import BaseModel, ConfigDict, EmailStr, Field


class DestinataireCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(min_length=5, max_length=20)
    adresse: str = Field(min_length=3, max_length=255)
    owner_id: int | None = Field(default=None, gt=0)


class DestinataireUpdate(DestinataireCreate):
    pass


class DestinataireResponse(DestinataireCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
