from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.modules.Historique.router import router as historique_router
from app.modules.ai.router import router as ai_router
from app.modules.auth.router import router as auth_router
from app.modules.colis.router import public_router, router as colis_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.expediteurs.router import router as clients_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router

app = FastAPI(title="SmartLogi API")
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Total-Count"],
)

for router in (zones_router, livreurs_router, clients_router, destinataires_router, colis_router, historique_router):
    app.include_router(router, prefix="/api")

app.include_router(auth_router)
app.include_router(ai_router)
if settings.PUBLIC_TRACKING_ENABLED:
    app.include_router(public_router, prefix="/api")
