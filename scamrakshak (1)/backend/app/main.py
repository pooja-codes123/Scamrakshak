"""Main FastAPI application entry point for ScamRakshak."""

import time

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
from app.schemas.requests import MAX_IMAGE_BYTES
from app.security import (
    InMemoryRateLimiter,
    configure_privacy_safe_logging,
    extract_client_ip,
    logger,
    parse_trusted_proxy_networks,
)

# 10 MB image cap + up to 256 KB multipart boundary/form fields
MAX_MULTIPART_BODY_BYTES = MAX_IMAGE_BYTES + 262_144


class _PayloadTooLargeError(Exception):
    pass


def _apply_security_headers(response, request: Request, environment: str) -> None:
    path = request.url.path
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault(
        "Permissions-Policy", "geolocation=(), microphone=(), camera=()"
    )
    if path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
        response.headers.setdefault("Pragma", "no-cache")
    if environment.lower() == "production" and (
        request.url.scheme == "https"
        or (
            settings.trust_proxy_headers
            and request.headers.get("x-forwarded-proto", "").lower() == "https"
        )
    ):
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )


def _sanitize_validation_errors(raw_errors: list[dict]) -> list[dict]:
    """Return structural validation errors without echoing raw user input strings."""
    cleaned: list[dict] = []
    for err in raw_errors:
        cleaned.append(
            {
                "loc": err.get("loc"),
                "msg": err.get("msg"),
                "type": err.get("type"),
            }
        )
    return cleaned


def create_app(
    *,
    rate_limit_requests: int | None = None,
    rate_limit_window_seconds: int | None = None,
    max_json_body_bytes: int | None = None,
    trust_proxy_headers: bool | None = None,
    trusted_proxy_ips: tuple[str, ...] | None = None,
) -> FastAPI:
    configure_privacy_safe_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="ScamRakshak backend API — Detect. Understand. Protect.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    limiter = InMemoryRateLimiter(
        max_requests=rate_limit_requests or settings.rate_limit_requests,
        window_seconds=rate_limit_window_seconds or settings.rate_limit_window_seconds,
    )
    application.state.rate_limiter = limiter
    json_limit = max_json_body_bytes or settings.max_json_body_bytes
    use_proxy_headers = (
        settings.trust_proxy_headers
        if trust_proxy_headers is None
        else trust_proxy_headers
    )
    trusted_networks = parse_trusted_proxy_networks(
        settings.trusted_proxy_ips if trusted_proxy_ips is None else trusted_proxy_ips
    )

    @application.middleware("http")
    async def security_and_limits_middleware(request: Request, call_next):
        started = time.monotonic()
        path = request.url.path

        # 1. Enforce rate limiting on scanner endpoints only
        if settings.rate_limit_enabled and path.startswith(f"{settings.api_v1_prefix}/scan"):
            client_ip = extract_client_ip(
                request,
                trust_proxy_headers=use_proxy_headers,
                trusted_networks=trusted_networks,
            )
            allowed, retry_after = limiter.check(client_ip)
            if not allowed:
                resp = JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "success": False,
                        "error": "Too many scan requests. Please wait a moment and try again.",
                        "detail": {"retry_after_seconds": retry_after},
                    },
                    headers={"Retry-After": str(retry_after)},
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp

        # 2. Validate Content-Length and enforce chunk-bounded JSON payload limit
        content_type = (request.headers.get("content-type") or "").lower()
        raw_len = request.headers.get("content-length")
        if raw_len is not None:
            if not raw_len.strip().isdigit():
                resp = JSONResponse(
                    status_code=400,
                    content={
                        "success": False,
                        "error": "Invalid Content-Length header.",
                    },
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp
            declared_len = int(raw_len.strip())
            if "multipart/form-data" in content_type and declared_len > MAX_MULTIPART_BODY_BYTES:
                resp = JSONResponse(
                    status_code=413,
                    content={
                        "success": False,
                        "error": "Uploaded payload exceeds the maximum allowed size of 10 MB.",
                    },
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp
            if (
                request.method in {"POST", "PUT", "PATCH"}
                and "multipart/form-data" not in content_type
                and declared_len > json_limit
            ):
                resp = JSONResponse(
                    status_code=413,
                    content={
                        "success": False,
                        "error": "Request JSON payload exceeds the allowed size limit.",
                    },
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp

        if request.method in {"POST", "PUT", "PATCH"} and "application/json" in content_type:
            orig_receive = request._receive
            received_bytes = 0

            async def bounded_receive():
                nonlocal received_bytes
                message = await orig_receive()
                if message.get("type") == "http.request":
                    chunk = message.get("body", b"")
                    received_bytes += len(chunk)
                    if received_bytes > json_limit:
                        raise _PayloadTooLargeError()
                return message

            request._receive = bounded_receive
            try:
                body_bytes = await request.body()
            except _PayloadTooLargeError:
                resp = JSONResponse(
                    status_code=413,
                    content={
                        "success": False,
                        "error": "Request JSON payload exceeds the allowed size limit.",
                    },
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp

            if len(body_bytes) > json_limit:
                resp = JSONResponse(
                    status_code=413,
                    content={
                        "success": False,
                        "error": "Request JSON payload exceeds the allowed size limit.",
                    },
                )
                _apply_security_headers(resp, request, settings.environment)
                return resp

        response = await call_next(request)
        _apply_security_headers(response, request, settings.environment)

        elapsed_ms = round((time.monotonic() - started) * 1000, 1)
        logger.debug(
            "http_request method=%s path=%s status=%s duration_ms=%s",
            request.method,
            path,
            response.status_code,
            elapsed_ms,
        )
        return response

    # Registered AFTER the HTTP middleware so CORSMiddleware stays outermost
    # and attaches CORS headers even to 413 / 429 responses.
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=settings.allow_credentials,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = _sanitize_validation_errors(jsonable_encoder(exc.errors()))
        first_message = (
            str(errors[0].get("msg", "Invalid request data."))
            if errors
            else "Invalid request data."
        )
        return JSONResponse(
            status_code=getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422),
            content={"success": False, "error": first_message, "detail": errors},
        )

    @application.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "Request failed."
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": message, "detail": exc.detail},
        )

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.error("unhandled_error path=%s type=%s", request.url.path, type(exc).__name__)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "An unexpected internal server error occurred.",
            },
        )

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