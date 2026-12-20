from .models import Livreur
from .schemas import LivreurCreate, LivreurResponse, LivreurUpdate


class LivreurMapper:
    @staticmethod
    def to_model(data: LivreurCreate) -> Livreur:
        return Livreur(**data.model_dump())

    @staticmethod
    def to_response(model: Livreur) -> LivreurResponse:
        return LivreurResponse.model_validate(model)

    @staticmethod
    def update_model(model: Livreur, data: LivreurUpdate) -> None:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(model, field, value)
