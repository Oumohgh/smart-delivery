
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.service_impl import ColisServiceImpl


def get_colis_service(db: Session = Depends(get_db)):
    return ColisServiceImpl(db)
