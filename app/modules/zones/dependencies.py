from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.service_impl import ZoneServiceImpl


def get_zone_service(db: Session = Depends(get_db)):
    return ZoneServiceImpl(db)
