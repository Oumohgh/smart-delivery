from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    code_postal: str = Field(min_length=1, max_length=10)

class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    code_postal: str | None = Field(default=None, min_length=1, max_length=10)

class ZoneResponse(BaseModel):
    id: int
    nom: str
    code_postal: str
    model_config = ConfigDict(from_attributes=True)