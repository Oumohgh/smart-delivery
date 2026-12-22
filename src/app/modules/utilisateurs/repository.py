from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Utilisateur


class UtilisateurRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.flush()
        self.db.refresh(utilisateur)
        return utilisateur

    def get_by_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def get_by_email(self, email: str) -> Utilisateur | None:
        statement = select(Utilisateur).where(
            Utilisateur.email == email.lower()
        )
        return self.db.scalar(statement)

    def get_all(self) -> list[Utilisateur]:
        statement = select(Utilisateur)
        return list(self.db.scalars(statement).all())

    def delete(self, utilisateur: Utilisateur) -> None:
        self.db.delete(utilisateur)
        self.db.flush()