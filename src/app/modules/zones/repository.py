from sqlalchemy.orm import Session
from .models import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone):
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        q: str | None = None,
        sort: str = "asc"
    ):

        query = self.db.query(Zone)

        if q:
            query = query.filter(
                Zone.nom.ilike(f"%{q}%") |
                Zone.code_postal.ilike(f"%{q}%")
            )

        total = query.count()

        if sort == "desc":
            query = query.order_by(Zone.id.desc())
        else:
            query = query.order_by(Zone.id.asc())

        zones = query.offset(
            (page - 1) * size
        ).limit(size).all()

        return zones, total

    def get_by_id(self, zone_id: int):
        return self.db.get(Zone, zone_id)

    def get_by_code_postal(self, code_postal: str):
        return self.db.query(Zone).filter(
            Zone.code_postal == code_postal
        ).first()

    def update(self, zone: Zone):
        self.db.flush()
        return zone

    def delete(self, zone: Zone):
        self.db.delete(zone)
        self.db.flush()