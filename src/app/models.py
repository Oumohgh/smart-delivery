"""Register all SQLAlchemy models for the API and Alembic."""

from app.modules.clients.models import Client
from app.modules.colis.models import Colis
from app.modules.destinataires.models import Destinataire
from app.modules.historique.models import HistoriqueLivraison
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

__all__ = ["Client", "Colis", "Destinataire", "HistoriqueLivraison", "Livreur", "Zone"]
