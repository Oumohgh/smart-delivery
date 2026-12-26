# Import all mapped classes before configuring SQLAlchemy or migrating.
from app.modules.Historique.models import HistoriqueLivraison
from app.modules.auth.models import User
from app.modules.colis.models import Colis, PreuveLivraison
from app.modules.destinataires.models import Destinataire
from app.modules.expediteurs.models import ClientExpediteur
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

__all__ = ["HistoriqueLivraison", "User", "Colis", "PreuveLivraison", "Destinataire",
           "ClientExpediteur", "Livreur", "Zone"]
