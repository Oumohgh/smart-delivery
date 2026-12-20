from typing import BinaryIO
from uuid import uuid4

from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.core.exceptions import InvalidData
from app.core.pagination import PaginatedResponse
from app.core.transactions import write_transaction
from app.modules.clients.exceptions import ClientNotFound
from app.modules.clients.repository import ClientRepository
from app.modules.destinataires.exceptions import DestinataireNotFound
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.historique.repository import HistoriqueRepository
from app.modules.livreurs.exceptions import LivreurNotFound
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.exceptions import ZoneNotFound
from app.modules.zones.repository import ZoneRepository

from .enum import StatutColis
from .exceptions import ColisNotFound, IncompatibleStatut, LivreurNonAssigne
from .mapper import ColisMapper
from .models import Colis
from .repository import ColisRepository
from .schemas import ColisCreate, ColisFiltres, ColisResponse, ColisUpdate, EtapeSuivi, SuiviResponse
from .service import ColisService
from .storage import PreuveStorage

STATUTS_AFFECTABLES = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.EN_STOCK}
STATUT_SUIVANT = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
}


class ColisServiceImpl(ColisService):
    def __init__(
        self,
        db: Session,
        repository: ColisRepository,
        historique: HistoriqueRepository,
        clients: ClientRepository,
        destinataires: DestinataireRepository,
        zones: ZoneRepository,
        livreurs: LivreurRepository,
        storage: PreuveStorage,
    ):
        self.db = db
        self.repository = repository
        self.historique = historique
        self.clients = clients
        self.destinataires = destinataires
        self.zones = zones
        self.livreurs = livreurs
        self.storage = storage

    def _get(self, colis_id: int, *, lock: bool = False) -> Colis:
        colis = self.repository.get_by_id(colis_id, lock=lock)
        if colis is None:
            raise ColisNotFound()
        return colis

    def _event(self, colis: Colis, commentaire: str) -> None:
        self.historique.append(colis.id, colis.statut, commentaire)

    def create(self, client_id: int, data: ColisCreate) -> ColisResponse:
        with write_transaction(self.db, unique_conflict="Numéro de suivi déjà utilisé"):
            if self.clients.get_by_id(client_id) is None:
                raise ClientNotFound()
            if self.destinataires.get_by_id(data.id_destinataire) is None:
                raise DestinataireNotFound()
            if self.zones.get_by_id(data.id_zone) is None:
                raise ZoneNotFound()
            colis = ColisMapper.to_model(data, client_id, f"SD-{uuid4().hex.upper()}")
            self.repository.create(colis)
            self._event(colis, f"Colis créé par le client expéditeur {client_id}")
            response = ColisMapper.to_response(colis)
        return response

    def get_by_id(self, colis_id: int) -> ColisResponse:
        return ColisMapper.to_response(self._get(colis_id))

    def list_all(
        self, filtres: ColisFiltres, *, client_id: int | None = None, livreur_id: int | None = None,
    ) -> PaginatedResponse[ColisResponse]:
        if client_id is not None and self.clients.get_by_id(client_id) is None:
            raise ClientNotFound()
        if livreur_id is not None and self.livreurs.get_by_id(livreur_id) is None:
            raise LivreurNotFound()
        rows, total = self.repository.get_all(filtres, client_id=client_id, livreur_id=livreur_id)
        return PaginatedResponse[ColisResponse].from_items(
            [ColisMapper.to_response(row) for row in rows], total, filtres,
        )

    def update(self, colis_id: int, data: ColisUpdate) -> ColisResponse:
        with write_transaction(self.db):
            colis = self._get(colis_id, lock=True)
            if colis.statut == StatutColis.LIVRE:
                raise IncompatibleStatut("Un colis livré ne peut plus être modifié")
            if colis.statut != StatutColis.CREE and data.model_fields_set - {"priorite"}:
                raise IncompatibleStatut("Seule la priorité est modifiable après la création")
            if data.id_destinataire is not None and self.destinataires.get_by_id(data.id_destinataire) is None:
                raise DestinataireNotFound()

            ancienne_zone = colis.id_zone
            ancien_livreur = colis.id_livreur
            zone_change = data.id_zone is not None and data.id_zone != ancienne_zone
            if zone_change and self.zones.get_by_id(data.id_zone) is None:
                raise ZoneNotFound()
            ColisMapper.update_model(colis, data)
            if zone_change and ancien_livreur is not None:
                colis.id_livreur = None
                self._event(
                    colis,
                    f"Affectation du livreur {ancien_livreur} annulée "
                    f"après le changement de zone {ancienne_zone} → {colis.id_zone}",
                )
            self.repository.update(colis)
            response = ColisMapper.to_response(colis)
        return response

    def delete(self, colis_id: int) -> None:
        with write_transaction(self.db):
            colis = self._get(colis_id, lock=True)
            if colis.statut != StatutColis.CREE:
                raise IncompatibleStatut("Seul un colis créé peut être supprimé")
            self.repository.delete(colis)

    def assign(self, colis_id: int, livreur_id: int) -> ColisResponse:
        with write_transaction(self.db):
            colis = self._get(colis_id, lock=True)
            if colis.statut not in STATUTS_AFFECTABLES:
                raise IncompatibleStatut("L'affectation est interdite à ce statut")

            # Le changement de zone du livreur utilise le même verrou.
            livreur = self.livreurs.get_by_id(livreur_id, lock=True)
            if livreur is None:
                raise LivreurNotFound()
            if livreur.id_zone != colis.id_zone:
                raise InvalidData("Le livreur doit appartenir à la zone du colis")

            ancien_livreur = colis.id_livreur
            colis.id_livreur = livreur_id
            commentaire = (
                f"Affectation au livreur {livreur_id}" if ancien_livreur is None
                else f"Affectation du livreur {ancien_livreur} au livreur {livreur_id}"
            )
            self.repository.update(colis)
            self._event(colis, commentaire)
            response = ColisMapper.to_response(colis)
        return response

    def transition(self, colis_id: int, livreur_id: int, cible: StatutColis) -> ColisResponse:
        with write_transaction(self.db):
            colis = self._get(colis_id, lock=True)
            if colis.id_livreur != livreur_id:
                raise LivreurNonAssigne()
            precedent = colis.statut
            if STATUT_SUIVANT.get(precedent) != cible:
                raise IncompatibleStatut(f"Transition interdite de {precedent.value} à {cible.value}")
            if cible == StatutColis.LIVRE and not colis.chemin_preuve_livraison:
                raise InvalidData("Une preuve est requise pour livrer le colis")
            colis.statut = cible
            self.repository.update(colis)
            self._event(colis, f"{precedent.value} → {cible.value} par le livreur {livreur_id}")
            response = ColisMapper.to_response(colis)
        return response

    def save_proof(self, colis_id: int, livreur_id: int, stream: BinaryIO) -> ColisResponse:
        nouvelle_preuve = None
        try:
            with write_transaction(self.db):
                colis = self._get(colis_id, lock=True)
                if colis.id_livreur != livreur_id:
                    raise LivreurNonAssigne()
                if colis.statut != StatutColis.EN_TRANSIT:
                    raise IncompatibleStatut("Le colis doit être en transit pour déposer une preuve")
                ancienne_preuve = colis.chemin_preuve_livraison
                nouvelle_preuve = self.storage.save(stream)
                colis.chemin_preuve_livraison = nouvelle_preuve
                self.repository.update(colis)
                response = ColisMapper.to_response(colis)
        except Exception as exc:
            # Une déconnexion au commit peut laisser son résultat indéterminé.
            if not isinstance(exc, DBAPIError) or not exc.connection_invalidated:
                self.storage.remove(nouvelle_preuve)
            raise
        self.storage.remove(ancienne_preuve)
        return response

    def track(self, numero_suivi: str) -> SuiviResponse:
        colis = self.repository.get_by_tracking(numero_suivi)
        if colis is None:
            raise ColisNotFound()
        historique = [
            EtapeSuivi.model_validate(event)
            for event in self.historique.list_for_colis(colis.id)
        ]
        return SuiviResponse(
            numero_suivi=colis.numero_suivi,
            statut=colis.statut,
            ville_destination=colis.ville_destination,
            date_creation=colis.date_creation,
            historique=historique,
        )
