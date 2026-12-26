
from sqlalchemy.orm import Session

from app.core.pagination import ReferenceFilters, reference_page

from app.modules.livreurs.models import Livreur


class LivreurRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def get_all(self, filters: ReferenceFilters):
        return reference_page(self.db.query(Livreur), Livreur, filters, (Livreur.nom, Livreur.prenom, Livreur.telephone, Livreur.vehicule))

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return (
            self.db.query(Livreur)
            .filter(Livreur.id == livreur_id)
            .first()
        )

    def update(self, livreur: Livreur) -> Livreur:
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()
