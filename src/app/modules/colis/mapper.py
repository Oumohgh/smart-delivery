from .enum import StatutColis
from .models import Colis
from .schemas import ColisCreate, ColisResponse, ColisUpdate


class ColisMapper:
    @staticmethod
    def to_model(data: ColisCreate, client_id: int, numero_suivi: str) -> Colis:
        return Colis(
            **data.model_dump(),
            id_client=client_id,
            numero_suivi=numero_suivi,
            statut=StatutColis.CREE,
            id_livreur=None,
        )

    @staticmethod
    def to_response(model: Colis) -> ColisResponse:
        return ColisResponse.model_validate(model)

    @staticmethod
    def update_model(model: Colis, data: ColisUpdate) -> None:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(model, field, value)
