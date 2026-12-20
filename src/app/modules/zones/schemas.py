from pydantic import ConfigDict, Field

from app.core.schemas import InputSchema, PatchSchema


class ZoneCreate(InputSchema):
    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)


class ZoneUpdate(PatchSchema):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    code_postal: str | None = Field(default=None, min_length=1, max_length=10)


class ZoneResponse(ZoneCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
