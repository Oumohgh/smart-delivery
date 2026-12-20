from .models import Zone
from .schemas import ZoneCreate, ZoneResponse, ZoneUpdate


class ZoneMapper:
    @staticmethod
    def to_model(data: ZoneCreate) -> Zone:
        return Zone(**data.model_dump())

    @staticmethod
    def to_response(model: Zone) -> ZoneResponse:
        return ZoneResponse.model_validate(model)

    @staticmethod
    def update_model(model: Zone, data: ZoneUpdate) -> None:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(model, field, value)
