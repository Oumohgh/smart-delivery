from sqlalchemy.orm import Session

from app.core.pagination import ReferenceFilters, reference_page
from app.modules.destinataires.models import Destinataire


class DestinataireRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        return self.update(destinataire)

    def get_all(self, filters: ReferenceFilters, scope):
        return reference_page(
            self.db.query(Destinataire).filter(scope), Destinataire, filters,
            (Destinataire.nom, Destinataire.prenom, Destinataire.email, Destinataire.telephone),
        )

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def update(self, destinataire: Destinataire) -> Destinataire:
        self.db.commit()
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()
