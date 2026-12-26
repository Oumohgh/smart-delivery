
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate


class LivreurMapper:

    @staticmethod
    def to_model(data: LivreurCreate) -> Livreur:
        return Livreur(
            nom=data.nom,
            prenom=data.prenom,
            telephone=data.telephone,
            vehicule=data.vehicule,
            zone_id=data.zone_id
        )
