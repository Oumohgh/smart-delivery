from .models import HistoriqueLivraison
from .schemas import HistoriqueResponse


class HistoriqueMapper:
    @staticmethod
    def to_response(event: HistoriqueLivraison) -> HistoriqueResponse:
        return HistoriqueResponse.model_validate(event)
