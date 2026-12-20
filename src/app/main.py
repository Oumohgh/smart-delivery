import logging

from fastapi import FastAPI

import app.models  # Register the ORM relationships before any repository uses them.
from app.core.config import settings
from app.core.exception_handlers import ErrorResponse, InvalidResponse, register_exception_handlers
from app.modules.clients.router import router as clients_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.historique.router import router as historique_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

app = FastAPI(
    title=settings.APP_NAME,
    responses={
        422: {"model": InvalidResponse, "description": "Données invalides"},
        500: {"model": ErrorResponse, "description": "Erreur interne"},
    },
)
register_exception_handlers(app)

app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(livreurs_router)
app.include_router(colis_router)
app.include_router(historique_router)


@app.get("/", tags=["API"])
def accueil():
    return {"application": settings.APP_NAME, "documentation": "/docs"}


def run() -> None:
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
