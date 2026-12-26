import re
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.Enums import Statut, UserRole
from app.modules.Historique.models import HistoriqueLivraison
from app.modules.auth.models import User
from app.modules.colis.access import authorized_colis, colis_scope
from app.modules.colis.mapper import ColisMapper
from app.modules.colis.proof import validate_proof
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssignment, ColisCreate, ColisFilters, ColisPriorityUpdate, ColisResponse,
    ColisStatusUpdate, ColisUpdate, DashboardResponse, PublicTracking, TrackingEvent,
)
from app.modules.colis.service import ColisService
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.expediteurs.repository import ClientExpediteurRepository
from app.modules.livreurs.models import Livreur
from app.modules.zones.repository import ZoneRepository

VALID_TRANSITIONS = {
    Statut.CREE: Statut.COLLECTE,
    Statut.COLLECTE: Statut.ENSTOCK,
    Statut.ENSTOCK: Statut.ENTRANSIT,
    Statut.ENTRANSIT: Statut.LIVRE,
}


def generate_tracking_number() -> str:
    return f"SL-{uuid4().hex.upper()}"


class ColisServiceImpl(ColisService):
    def __init__(self, db: Session):
        self.db = db
        self.repository = ColisRepository(db)
        self.client_repository = ClientExpediteurRepository(db)
        self.destinataire_repository = DestinataireRepository(db)
        self.zone_repository = ZoneRepository(db)

    def _check_assignment(self, zone_id: int, livreur_id: int | None) -> None:
        if livreur_id is not None:
            livreur = self.db.scalar(select(Livreur).where(Livreur.id == livreur_id).with_for_update())
            if livreur is None:
                raise HTTPException(404, "Livreur introuvable.")
            if livreur.zone_id != zone_id:
                raise HTTPException(409, "Le livreur et le colis doivent appartenir à la même zone.")

    def _check_relationships(self, expediteur_id, destinataire_id, zone_id, user):
        if self.client_repository.get_by_id(expediteur_id) is None:
            raise HTTPException(404, "Expéditeur introuvable.")
        destinataire = self.destinataire_repository.get_by_id(destinataire_id)
        if destinataire is None or (
            user.role == UserRole.CLIENT and destinataire.owner_id != expediteur_id
        ):
            raise HTTPException(404, "Destinataire introuvable.")
        if self.zone_repository.get_by_id(zone_id) is None:
            raise HTTPException(404, "Zone introuvable.")

    @staticmethod
    def validate_status_transition(current_status: Statut, new_status: Statut):
        if VALID_TRANSITIONS.get(current_status) != new_status:
            raise HTTPException(400, "Cette transition de statut est interdite.")

    def create_colis(self, data: ColisCreate, user: User) -> ColisResponse:
        expediteur_id = data.client_expediteur_id
        if data.status != Statut.CREE or data.chemin_preuve_livraison is not None:
            raise HTTPException(400, "Un nouveau colis commence au statut créé, sans preuve.")
        if user.role == UserRole.CLIENT:
            if user.client_expediteur_id is None:
                raise HTTPException(403, "Profil expéditeur requis.")
            if expediteur_id not in (None, user.client_expediteur_id) or data.livreur_id is not None:
                raise HTTPException(403, "Création hors du périmètre expéditeur.")
            expediteur_id = user.client_expediteur_id
        if expediteur_id is None:
            raise HTTPException(422, "Sélectionnez l’expéditeur du colis.")
        self._check_relationships(expediteur_id, data.destinataire_id, data.zone_id, user)
        self._check_assignment(data.zone_id, data.livreur_id)
        colis = ColisMapper.to_model(data, generate_tracking_number(), expediteur_id)
        initial = HistoriqueLivraison(statut=Statut.CREE, commentaire="Colis créé.")
        return ColisResponse.model_validate(self.repository.create(colis, initial))

    def get_colis_list(self, filters: ColisFilters, user: User) -> tuple[list[ColisResponse], int]:
        rows, total = self.repository.get_all(colis_scope(user), filters)
        return [ColisResponse.model_validate(row) for row in rows], total

    def get_colis(self, colis_id: int, user: User) -> ColisResponse:
        return ColisResponse.model_validate(authorized_colis(self.repository, colis_id, user))

    def _transition(self, colis, status: Statut, comment: str | None = None) -> HistoriqueLivraison:
        self.validate_status_transition(colis.Status, status)
        if colis.livreur_id is None:
            raise HTTPException(409, "Affectez un livreur avant de changer le statut.")
        colis.Status = status
        return HistoriqueLivraison(statut=status, commentaire=comment)

    def transition_colis(self, colis_id, data: ColisStatusUpdate, user) -> HistoriqueLivraison:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        event = self._transition(colis, data.statut, data.commentaire)
        self.repository.update(colis, event)
        return event

    def update_colis(self, colis_id: int, data: ColisUpdate, user: User) -> ColisResponse:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        updates = {
            "Description": data.description,
            "poids": data.poids,
            "Priorite": data.priorite,
            "Villedestination": data.ville_destination,
            "expediteur_id": data.client_expediteur_id,
            "destinataire_id": data.destinataire_id,
            "zone_id": data.zone_id,
            "livreur_id": data.livreur_id,
        }
        changed = {field for field, value in updates.items() if getattr(colis, field) != value}
        if data.chemin_preuve_livraison not in (None, f"/api/colis/{colis_id}/preuve") or (
            data.chemin_preuve_livraison is not None
            and data.chemin_preuve_livraison != colis.Cheminpreuvelivraison
        ):
            raise HTTPException(400, "Utilisez la route de dépôt de preuve.")
        if user.role != UserRole.GESTIONNAIRE and changed:
            raise HTTPException(403, "Le livreur peut uniquement changer le statut.")
        if colis.Status != Statut.CREE and changed & {"expediteur_id", "destinataire_id", "zone_id"}:
            raise HTTPException(409, "Les références du colis sont figées après la collecte.")
        if "livreur_id" in changed:
            self._check_reassignment(colis, data.livreur_id)
        if changed:
            self._check_relationships(data.client_expediteur_id, data.destinataire_id, data.zone_id, user)
            self._check_assignment(data.zone_id, data.livreur_id)
            for field, value in updates.items():
                setattr(colis, field, value)
        event = self._transition(colis, data.statut) if colis.Status != data.statut else None
        return ColisResponse.model_validate(self.repository.update(colis, event))

    @staticmethod
    def _check_reassignment(colis, livreur_id: int | None):
        if colis.Status == Statut.LIVRE or (livreur_id is None and colis.Status != Statut.CREE):
            raise HTTPException(409, "Cette réaffectation est incompatible avec le statut du colis.")

    def assign_colis(self, colis_id, data: ColisAssignment, user) -> ColisResponse:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        if colis.livreur_id != data.livreur_id:
            self._check_reassignment(colis, data.livreur_id)
            self._check_assignment(colis.zone_id, data.livreur_id)
            colis.livreur_id = data.livreur_id
            self.repository.update(colis)
        return ColisResponse.model_validate(colis)

    def set_priority(self, colis_id, data: ColisPriorityUpdate, user) -> ColisResponse:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        colis.Priorite = data.priorite
        return ColisResponse.model_validate(self.repository.update(colis))

    def delete_colis(self, colis_id: int, user: User) -> None:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        if self.repository.has_history(colis_id) or self.repository.get_proof(colis_id):
            raise HTTPException(409, "Ce colis possède une trace de livraison.")
        self.repository.delete(colis)

    def upload_proof(self, colis_id, filename, content_type, content, user) -> ColisResponse:
        colis = authorized_colis(self.repository, colis_id, user, lock=True)
        if colis.Status != Statut.LIVRE:
            raise HTTPException(409, "Le colis doit être livré avant le dépôt de la preuve.")
        if self.repository.get_proof(colis_id):
            raise HTTPException(409, "Une preuve existe déjà pour ce colis.")
        media_type = validate_proof(filename, content_type, content)
        return ColisResponse.model_validate(self.repository.save_proof(colis, media_type, content))

    def read_proof(self, colis_id, user):
        authorized_colis(self.repository, colis_id, user)
        proof = self.repository.get_proof(colis_id)
        if proof is None:
            raise HTTPException(404, "Preuve introuvable.")
        return proof

    def dashboard(self) -> DashboardResponse:
        recorded, unassigned = self.repository.dashboard()
        return DashboardResponse(
            total=sum(recorded.values()), a_affecter=unassigned,
            par_statut={statut: recorded.get(statut, 0) for statut in Statut},
        )

    def public_tracking(self, numero_suivi: str) -> PublicTracking:
        number = numero_suivi.strip().upper()
        colis = self.repository.get_by_numero_suivi(number) if re.fullmatch(r"SL-[0-9A-F]{32}", number) else None
        if colis is None:
            raise HTTPException(404, "Suivi introuvable.")
        return PublicTracking(
            numero_suivi=colis.NumeroSuivi, statut=colis.Status,
            historique=[TrackingEvent.model_validate(event) for event in colis.historique],
        )
