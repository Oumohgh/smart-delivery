
from sqlalchemy.orm import Session

from app.core.pagination import ReferenceFilters, reference_page

from app.modules.expediteurs.models import ClientExpediteur


class ClientExpediteurRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def get_all(self, filters: ReferenceFilters):
        return reference_page(self.db.query(ClientExpediteur), ClientExpediteur, filters, (ClientExpediteur.nom, ClientExpediteur.prenom, ClientExpediteur.email, ClientExpediteur.telephone))

    def get_by_id(self, client_id: int) -> ClientExpediteur | None:
        return (
            self.db.query(ClientExpediteur)
            .filter(ClientExpediteur.id == client_id)
            .first()
        )

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        return (
            self.db.query(ClientExpediteur)
            .filter(ClientExpediteur.email == email)
            .first()
        )

    def update(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.commit()
