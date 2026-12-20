from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.repository import ZoneRepository

from .repository import LivreurRepository
from .service import LivreurService
from .service_impl import LivreurServiceImpl


def get_livreur_service(db: Annotated[Session, Depends(get_db)]) -> LivreurService:
    return LivreurServiceImpl(LivreurRepository(db), db, ZoneRepository(db))


LivreurServiceDep = Annotated[LivreurService, Depends(get_livreur_service)]
