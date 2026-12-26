
from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.expediteurs.service_impl import ClientExpediteurServiceImpl


def get_client_service(db: Session = Depends(get_db)):
    return ClientExpediteurServiceImpl(db)
