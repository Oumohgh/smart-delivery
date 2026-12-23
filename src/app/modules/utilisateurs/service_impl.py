from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password, verify_password
from app.core.exceptions import (
    ResourceNotFound,
    ResourceConflict,
    ValidationError,
    ForbiddenOperation
)

from .service import UtilisateurService
from .repository import UtilisateurRepository
from .schemas import UtilisateurCreate, UtilisateurResponse
from .mapper import UtilisateurMapper
from .enums import RoleUtilisateur


class UtilisateurServiceImpl(UtilisateurService):

    def __init__(
        self,
        repository: UtilisateurRepository,
        livreur_service,
        client_service
    ):
        self.repository = repository
        self.livreur_service = livreur_service
        self.client_service = client_service

    # Création d'un compte
    def create(self, data: UtilisateurCreate) -> UtilisateurResponse:

        if self.repository.get_by_email(data.email):
            raise ResourceConflict("Email déjà utilisé")

        self.validate_role(data)

        try:
            hashed_password = hash_password(data.mot_de_passe)
        except ValueError:
            raise ValidationError("Mot de passe invalide")

        utilisateur = UtilisateurMapper.to_model(
            data,
            hashed_password
        )

        try:
            utilisateur = self.repository.create(utilisateur)

            response = UtilisateurMapper.to_response(utilisateur)

            self.repository.db.commit()

            return response

        except IntegrityError:
            self.repository.db.rollback()
            raise ResourceConflict("Conflit de données")

        except Exception:
            self.repository.db.rollback()
            raise

    # Récupération d'un utilisateur
    def get_by_id(self, utilisateur_id: int) -> UtilisateurResponse:

        utilisateur = self.repository.get_by_id(utilisateur_id)

        if utilisateur is None:
            raise ResourceNotFound("Utilisateur introuvable")

        return UtilisateurMapper.to_response(utilisateur)

    # Récupération de tous les utilisateurs
    def get_all(self) -> list[UtilisateurResponse]:

        utilisateurs = self.repository.get_all()

        return [
            UtilisateurMapper.to_response(utilisateur)
            for utilisateur in utilisateurs
        ]

    # Suppression d'un compte
    def delete(
        self,
        utilisateur_id: int,
        current_user_id: int
    ) -> None:

        utilisateur = self.repository.get_by_id(utilisateur_id)

        if utilisateur is None:
            raise ResourceNotFound("Utilisateur introuvable")

        if utilisateur_id == current_user_id:
            raise ForbiddenOperation(
                "Impossible de supprimer votre propre compte"
            )

        if utilisateur.role == RoleUtilisateur.LIVREUR:

            if self.livreur_service.has_non_delivered_colis(
                utilisateur.id_livreur
            ):
                raise ResourceConflict(
                    "Ce livreur possède des colis non livrés"
                )

        try:
            self.repository.delete(utilisateur)
            self.repository.db.commit()

        except IntegrityError:
            self.repository.db.rollback()
            raise ResourceConflict("Suppression impossible")

        except Exception:
            self.repository.db.rollback()
            raise

    # Vérification des identifiants
    def authenticate(
        self,
        email: str,
        password: str
    ) -> UtilisateurResponse | None:

        utilisateur = self.repository.get_by_email(email)

        if utilisateur is None:
            return None

        if not verify_password(
            password,
            utilisateur.mot_de_passe_hash
        ):
            return None

        return UtilisateurMapper.to_response(utilisateur)

    # Validation du role et des associations
    def validate_role(self, data: UtilisateurCreate) -> None:

        if data.role == RoleUtilisateur.GESTIONNAIRE:

            if (data.id_livreur is not None or data.id_client_expediteur is not None):
                raise ValidationError("Un gestionnaire ne doit avoir aucune association")

        elif data.role == RoleUtilisateur.LIVREUR:

            if (data.id_livreur is None or data.id_client_expediteur is not None):
                raise ValidationError("Association livreur invalide")

            if self.livreur_service.get_by_id(data.id_livreur) is None:
                raise ResourceNotFound("Livreur introuvable")

            if self.repository.get_by_livreur_id(data.id_livreur):
                raise ResourceConflict("Ce livreur possède déjà un compte")

        elif data.role == RoleUtilisateur.CLIENT:

            if (data.id_client_expediteur is None or data.id_livreur is not None):
                raise ValidationError("Association client invalide")

            if self.client_service.get_by_id(data.id_client_expediteur) is None:
                raise ResourceNotFound("Client introuvable")

            if self.repository.get_by_client_id(data.id_client_expediteur):
                raise ResourceConflict("Ce client possède déjà un compte")