
from app.modules.expediteurs.models import ClientExpediteur
from app.modules.expediteurs.schemas import ClientExpediteurCreate


class ClientExpediteurMapper:

    @staticmethod
    def to_model(data: ClientExpediteurCreate) -> ClientExpediteur:
        return ClientExpediteur(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            telephone=data.telephone,
            adresse=data.adresse
        )
