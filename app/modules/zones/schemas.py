from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    code_postal: str = Field(min_length=1, max_length=20)


class ZoneUpdate(BaseModel):
    # PUT replaces the zone's editable data, so both fields are required.
    nom: str = Field(min_length=2, max_length=100)
    code_postal: str = Field(min_length=1, max_length=20)

    
class ZoneResponse(BaseModel):
    id: int
    nom: str
    code_postal: str

    model_config = ConfigDict(from_attributes=True)