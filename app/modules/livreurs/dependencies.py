
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreurs.service_impl import LivreurServiceImpl


def get_livreur_service(
    db: Session = Depends(get_db)
):
    return LivreurServiceImpl(db)
