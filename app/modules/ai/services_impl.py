import json

from fastapi import HTTPException

from app.modules.ai.groq_client import GroqClient, GroqUnavailableError
from app.modules.ai.prompts import SYSTEM_PROMPT
from app.modules.auth.models import User
from app.modules.colis.access import authorized_colis
from app.modules.colis.repository import ColisRepository


class AIServiceImpl:
    def __init__(self, colis_repository: ColisRepository, groq_client: GroqClient | None = None):
        self.colis_repository = colis_repository
        self.groq_client = groq_client or GroqClient()

    def ask_about_colis(self, colis_id: int, question: str, user: User) -> str:
        context = self.get_colis_context(colis_id, user)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(
                {"colis": context, "question": question}, ensure_ascii=False
            )},
        ]
        try:
            return self.groq_client.generate_response(messages)
        except GroqUnavailableError as exc:
            raise HTTPException(503, "L’assistant est temporairement indisponible.") from exc

    def get_colis_context(self, colis_id: int, user: User) -> dict:
        colis = authorized_colis(self.colis_repository, colis_id, user)
        return {
            "numero_suivi": colis.NumeroSuivi,
            "description": colis.Description,
            "statut": colis.Status.value,
            "priorite": colis.Priorite.value,
            "ville_destination": colis.Villedestination,
            "historique": [
                {"statut": event.statut.value, "date": event.date_changement.isoformat(),
                 "commentaire": event.commentaire}
                for event in colis.historique[-20:]
            ],
        }
