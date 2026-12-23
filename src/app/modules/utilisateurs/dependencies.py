from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.clients.dependencies import get_client_service

from .repository import UtilisateurRepository
from .service import UtilisateurService
from .service_impl import UtilisateurServiceImpl


def get_utilisateur_repository(db: Session = Depends(get_db)) -> UtilisateurRepository:

    return UtilisateurRepository(db)


def get_utilisateur_service(
    repository: UtilisateurRepository = Depends(get_utilisateur_repository),livreur_service = Depends(get_livreur_service),client_service = Depends(get_client_service)) -> UtilisateurService:
    return UtilisateurServiceImpl(repository,livreur_service,client_service)