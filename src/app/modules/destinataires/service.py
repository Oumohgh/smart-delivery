from app.core.crud import ReferenceService

from .schemas import DestinataireCreate, DestinataireResponse, DestinataireUpdate


class DestinataireService(ReferenceService[DestinataireCreate, DestinataireUpdate, DestinataireResponse]):
    """Contrat des opérations de gestion des destinataires."""
