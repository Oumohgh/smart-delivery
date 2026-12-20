import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .exceptions import SDMSException

logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    detail: str


class FieldError(BaseModel):
    location: list[str | int]
    message: str


class InvalidResponse(ErrorResponse):
    errors: list[FieldError] | None = None


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SDMSException)
    async def business_error(_request: Request, exc: SDMSException) -> JSONResponse:
        return JSONResponse({"detail": exc.message}, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            {"location": error["loc"], "message": error["msg"]}
            for error in exc.errors()
        ]
        return JSONResponse({"detail": "Données invalides", "errors": errors}, status_code=422)

    @app.exception_handler(Exception)
    async def internal_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.error("Erreur interne SDMS", exc_info=exc)
        return JSONResponse({"detail": "Erreur interne du serveur"}, status_code=500)
