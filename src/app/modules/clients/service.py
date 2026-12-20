from app.core.crud import ReferenceService

from .schemas import ClientCreate, ClientResponse, ClientUpdate


class ClientService(ReferenceService[ClientCreate, ClientUpdate, ClientResponse]):
    """Contrat des opérations de gestion des clients expéditeurs."""
