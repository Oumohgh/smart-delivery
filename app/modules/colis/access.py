from fastapi import HTTPException
from sqlalchemy import false, true

from app.core.Enums import UserRole
from app.modules.auth.models import User
from app.modules.colis.models import Colis


def colis_scope(user: User):
    if user.role == UserRole.GESTIONNAIRE:
        return true()
    if user.role == UserRole.CLIENT and user.client_expediteur_id is not None:
        return Colis.expediteur_id == user.client_expediteur_id
    if user.role == UserRole.LIVREUR and user.livreur_id is not None:
        return Colis.livreur_id == user.livreur_id
    return false()


def authorized_colis(repository, colis_id: int, user: User, *, lock: bool = False) -> Colis:
    colis = repository.get_by_id(colis_id, scope=colis_scope(user), lock=lock)
    if colis is None:
        raise HTTPException(404, "Colis introuvable.")
    return colis
