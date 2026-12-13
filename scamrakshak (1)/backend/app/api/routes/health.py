"""Health check endpoint for ScamRakshak backend."""

from fastapi import APIRouter

from app.config import settings
from app.detection.ml_classifier import get_ml_classifier
from app.ocr.tesseract_ocr import LANG_CODE_MAP, check_ocr_availability
from app.schemas.responses import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check backend health and module readiness",
)
def health_check() -> HealthResponse:
    classifier = get_ml_classifier()
    ocr_info = check_ocr_availability()
    ocr_status = "available" if ocr_info["available"] else "unavailable_tesseract_missing"

    installed_set = set(ocr_info.get("installed_languages") or [])
    supported_installed = [
        code for code in LANG_CODE_MAP.values() if code in installed_set
    ]
    ocr_languages_ready = ",".join(supported_installed) if supported_installed else "none"

    has_threat_intel = bool(
        settings.urlhaus_enabled or settings.google_safe_browsing_api_key
    )
    url_threat_intel = "configured" if has_threat_intel else "disabled"

    return HealthResponse(
        success=True,
        status="healthy",
        application_name=settings.app_name,
        version=settings.app_version,
        model_status=classifier.status_label,
        services={
            "api": "available",
            "message_scanner": "available",
            "screenshot_ocr": ocr_status,
            "ocr_languages_ready": ocr_languages_ready,
            "url_scanner": "available",
            "url_threat_intel": url_threat_intel,
        },
    )