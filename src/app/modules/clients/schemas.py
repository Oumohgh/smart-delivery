from pydantic import ConfigDict, EmailStr, Field, field_validator

from app.core.schemas import InputSchema, PatchSchema


class ClientCreate(InputSchema):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    telephone: str = Field(min_length=1, max_length=30)
    adresse: str = Field(min_length=1, max_length=255)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()


class ClientUpdate(PatchSchema):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=255)
    telephone: str | None = Field(default=None, min_length=1, max_length=30)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str | None) -> str | None:
        return value.lower() if value is not None else None


class ClientResponse(ClientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
