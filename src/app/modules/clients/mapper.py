from .models import Client
from .schemas import ClientCreate, ClientResponse, ClientUpdate


class ClientMapper:
    @staticmethod
    def to_model(data: ClientCreate) -> Client:
        return Client(**data.model_dump())

    @staticmethod
    def to_response(model: Client) -> ClientResponse:
        return ClientResponse.model_validate(model)

    @staticmethod
    def update_model(model: Client, data: ClientUpdate) -> None:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(model, field, value)
