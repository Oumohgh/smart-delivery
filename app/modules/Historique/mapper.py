
from app.modules.Historique.models import HistoriqueLivraison
from app.modules.Historique.schemas import HistoriqueLivraisonCreate


class HistoriqueLivraisonMapper:

    @staticmethod
    def to_model(
        data: HistoriqueLivraisonCreate,
        colis_id: int
    ) -> HistoriqueLivraison:

        return HistoriqueLivraison(
            statut=data.statut,
            commentaire=data.commentaire,
            colis_id=colis_id
        )
