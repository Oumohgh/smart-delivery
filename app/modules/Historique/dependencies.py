
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.Historique.service_impl import (
    HistoriqueLivraisonServiceImpl
)


def get_historique_service(db: Session = Depends(get_db)):
    return HistoriqueLivraisonServiceImpl(db)
