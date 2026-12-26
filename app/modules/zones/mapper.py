from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate


class ZoneMapper:

    @staticmethod
    def to_model(data: ZoneCreate) -> Zone:
        return Zone(
            nom=data.nom,
            code_postal=data.code_postal
        )