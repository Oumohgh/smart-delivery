
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate


class DestinataireMapper:

    @staticmethod
    def to_model(data: DestinataireCreate) -> Destinataire:
        return Destinataire(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            telephone=data.telephone,
            adresse=data.adresse
        )
