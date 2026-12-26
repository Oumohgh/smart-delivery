
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.destinataires.service_impl import DestinataireServiceImpl


def get_destinataire_service(db: Session = Depends(get_db)):
    return DestinataireServiceImpl(db)
