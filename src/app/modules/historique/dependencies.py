from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.repository import ColisRepository

from .repository import HistoriqueRepository
from .service import HistoriqueService
from .service_impl import HistoriqueServiceImpl


def get_historique_service(db: Annotated[Session, Depends(get_db)]) -> HistoriqueService:
    return HistoriqueServiceImpl(HistoriqueRepository(db), ColisRepository(db))


HistoriqueServiceDep = Annotated[HistoriqueService, Depends(get_historique_service)]
