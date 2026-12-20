from typing import Annotated

from fastapi import APIRouter, Path

from .dependencies import HistoriqueServiceDep
from .schemas import HistoriqueResponse

router = APIRouter(prefix="/colis", tags=["Historique"])


@router.get("/{colis_id}/historique", response_model=list[HistoriqueResponse])
def historique_du_colis(colis_id: Annotated[int, Path(gt=0)], service: HistoriqueServiceDep):
    return service.list_for_colis(colis_id)
