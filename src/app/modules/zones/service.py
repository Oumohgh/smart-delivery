from app.core.crud import ReferenceService

from .schemas import ZoneCreate, ZoneResponse, ZoneUpdate


class ZoneService(ReferenceService[ZoneCreate, ZoneUpdate, ZoneResponse]):
    """Contrat des opérations de gestion des zones."""
