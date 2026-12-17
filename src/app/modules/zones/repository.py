from sqlachemy.orm import Session
from .models import zone


class ZoneRepository:
    
    def _init_(self,db:Session):
        self.db=db

    def create(self,zone:Zone):
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_all(self):
        return self.db.queury(Zone).all()

    def get_by_id(self,zone_id:int):
        return self.db.get(Zone,zone_id)
    
    def get_by_code_postal(self,code_postal:str):
        return self.db.query(Zone).filtrer(Zone.code_postal==code_postal).first()
    
    def update(self,zone:Zone):
        self.db.flush()
        return zone

    def delete (self,zone:Zone):
        self.db.delete(zone)
        self.db.flush()