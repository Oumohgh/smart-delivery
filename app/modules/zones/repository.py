from sqlalchemy.orm import Session

from app.core.pagination import ReferenceFilters, reference_page
from app.modules.zones.models import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone 

    def get_all(self, filters: ReferenceFilters):
        return reference_page(self.db.query(Zone), Zone, filters, (Zone.nom, Zone.code_postal))

    def get_by_id(self, zone_id: int) -> Zone | None:
        return (
            self.db.query(Zone)
            .filter(Zone.id == zone_id)
            .first()
        )

    def get_by_nom(self, nom: str) -> Zone | None:
        return (
            self.db.query(Zone)
            .filter(Zone.nom == nom)
            .first()
        )

    def get_by_code_postal(self, code_postal: str) -> Zone | None:
        return (
            self.db.query(Zone)
            .filter(Zone.code_postal == code_postal)
            .first()
        )

    def update(self, zone: Zone) -> Zone:
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()