from app.core.crud import ReferenceService

from .schemas import LivreurCreate, LivreurResponse, LivreurUpdate


class LivreurService(ReferenceService[LivreurCreate, LivreurUpdate, LivreurResponse]):
    """Contrat des opérations de gestion des livreurs."""
