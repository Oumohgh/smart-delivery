from .models import Utilisateur
from .schemas import UtilisateurCreate, UtilisateurResponse


class UtilisateurMapper:

    @staticmethod
    def to_model(data: UtilisateurCreate,hashed_password: str) -> Utilisateur:

        return Utilisateur(email=data.email.lower(),
            mot_de_passe_hash=hashed_password,
            role=data.role,
            id_livreur=data.id_livreur,
            id_client_expediteur=data.id_client_expediteur)

    @staticmethod
    def to_response(utilisateur: Utilisateur) -> UtilisateurResponse:

        return UtilisateurResponse.model_validate(utilisateur)