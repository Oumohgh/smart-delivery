from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.ai.schemas import AIQuestion, AIResponse
from app.modules.ai.services_impl import AIServiceImpl
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.models import User
from app.modules.colis.repository import ColisRepository

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])


@router.post("/colis/{colis_id}/ask", response_model=AIResponse)
def ask_about_colis(
    colis_id: int, data: AIQuestion,
    db: Annotated[Session, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)],
):
    service = AIServiceImpl(ColisRepository(db))
    return AIResponse(colis_id=colis_id, answer=service.ask_about_colis(colis_id, data.question, current_user))
