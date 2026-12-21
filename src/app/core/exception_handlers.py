import logging
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from .exceptions import SDMSException

logger = logging.getLogger(__name__)

ERROR_CODES = {
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    500: "INTERNAL_ERROR",
}
HTTP_MESSAGES = {
    403: "Accès interdit",
    404: "Ressource introuvable",
    405: "Méthode non autorisée",
    409: "Conflit",
    422: "Données invalides",
    500: "Erreur interne du serveur",
}


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


def error_response(
    status_code: int, message: str, *, headers: dict[str, str] | None = None,
) -> JSONResponse:
    detail = ErrorDetail(code=ERROR_CODES.get(status_code, "HTTP_ERROR"), message=message)
    return JSONResponse(
        ErrorResponse(error=detail).model_dump(), status_code=status_code, headers=headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(SDMSException)
    async def business_error(_request: Request, exc: SDMSException) -> JSONResponse:
        return error_response(exc.status_code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _exc: RequestValidationError) -> JSONResponse:
        return error_response(422, HTTP_MESSAGES[422])

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        message = HTTP_MESSAGES.get(exc.status_code, "Requête refusée")
        return error_response(exc.status_code, message, headers=exc.headers)

    @app.middleware("http")
    async def internal_error(
        request: Request, call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        try:
            return await call_next(request)
        except Exception as exc:
            # Handle route failures before the ASGI server logs their raw exception.
            route = getattr(request.scope.get("route"), "path", "<inconnue>")
            logger.error("Erreur interne SDMS sur %s (%s)", route, type(exc).__name__)
            return error_response(500, HTTP_MESSAGES[500])
