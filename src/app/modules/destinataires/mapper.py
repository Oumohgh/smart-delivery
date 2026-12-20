from .models import Destinataire
from .schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate


class DestinataireMapper:
    @staticmethod
    def to_model(data: DestinataireCreate) -> Destinataire:
        return Destinataire(**data.model_dump())

    @staticmethod
    def to_response(model: Destinataire) -> DestinataireResponse:
        return DestinataireResponse.model_validate(model)

    @staticmethod
    def update_model(model: Destinataire, data: DestinataireUpdate) -> None:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(model, field, value)
