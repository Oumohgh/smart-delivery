from .models import Zone
from .schemas import ZoneCreate, ZoneUpdate, ZoneResponse

class ZoneMapper:

    @staticmethod
    def to_model(data: ZoneCreate) -> Zone:
        return Zone(nom=data.nom,code_postal=data.code_postal)