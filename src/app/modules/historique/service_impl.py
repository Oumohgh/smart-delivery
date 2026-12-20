from app.modules.colis.repository import ColisRepository

from .exceptions import HistoriqueColisNotFound
from .mapper import HistoriqueMapper
from .repository import HistoriqueRepository
from .schemas import HistoriqueResponse
from .service import HistoriqueService


class HistoriqueServiceImpl(HistoriqueService):
    def __init__(self, repository: HistoriqueRepository, colis: ColisRepository):
        self.repository = repository
        self.colis = colis

    def list_for_colis(self, colis_id: int) -> list[HistoriqueResponse]:
        if self.colis.get_by_id(colis_id) is None:
            raise HistoriqueColisNotFound()
        return [
            HistoriqueMapper.to_response(event)
            for event in self.repository.list_for_colis(colis_id)
        ]
