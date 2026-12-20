from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.modules.clients.repository import ClientRepository
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique.repository import HistoriqueRepository
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

from .repository import ColisRepository
from .service import ColisService
from .service_impl import ColisServiceImpl
from .storage import PreuveStorage


def get_colis_service(db: Annotated[Session, Depends(get_db)]) -> ColisService:
    return ColisServiceImpl(
        db,
        ColisRepository(db),
        HistoriqueRepository(db),
        ClientRepository(db),
        DestinataireRepository(db),
        ZoneRepository(db),
        LivreurRepository(db),
        PreuveStorage(settings.UPLOAD_DIR, settings.MAX_FILE_SIZE),
    )


ColisServiceDep = Annotated[ColisService, Depends(get_colis_service)]
