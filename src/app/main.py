from fastapi import FastAPI
from app.modules.zones.router import router as zone_router

app = FastAPI(title="Smart Delivery")

app.include_router(zone_router)

