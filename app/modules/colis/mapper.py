from app.core.Enums import Statut
from app.modules.colis.models import Colis
from app.modules.colis.schemas import ColisCreate


class ColisMapper:
    @staticmethod
    def to_model(data: ColisCreate, tracking_number: str, expediteur_id: int) -> Colis:
        return Colis(
            NumeroSuivi=tracking_number,
            Description=data.description,
            poids=data.poids,
            Status=Statut.CREE,
            Priorite=data.priorite,
            Villedestination=data.ville_destination,
            expediteur_id=expediteur_id,
            destinataire_id=data.destinataire_id,
            zone_id=data.zone_id,
            livreur_id=data.livreur_id,
        )
