"""Main FastAPI application entry point for ScamRakshak."""

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes.health import router as health_router
from app.api.routes.scan import router as scan_router
from app.config import settings
from app.detection.ml_classifier import get_ml_classifier


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="ScamRakshak backend API — Detect. Understand. Protect.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=settings.allow_credentials,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = jsonable_encoder(exc.errors())
        first_message = str(errors[0].get("msg", "Invalid request data.")) if errors else "Invalid request data."
        return JSONResponse(
            status_code=getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422),
            content={"success": False, "error": first_message, "detail": errors},
        )

    @application.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "Request failed."
        return JSONResponse(status_code=exc.status_code, content={"success": False, "error": message, "detail": exc.detail})

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"success": False, "error": "An unexpected internal server error occurred."})

    @application.get("/", tags=["Root"])
    def read_root() -> dict[str, object]:
        return {
            "success": True,
            "application_name": settings.app_name,
            "version": settings.app_version,
            "message": "ScamRakshak API is running. Visit /docs or /api/v1/health.",
        }

    get_ml_classifier()
    application.include_router(health_router, prefix=settings.api_v1_prefix)
    application.include_router(scan_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
