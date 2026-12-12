"""Health check endpoint for ScamRakshak backend."""

from fastapi import APIRouter

from app.config import settings
from app.detection.ml_classifier import get_ml_classifier
from app.ocr.tesseract_ocr import check_ocr_availability
from app.schemas.responses import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Check backend health and module readiness")
def health_check() -> HealthResponse:
    classifier = get_ml_classifier()
    ocr_info = check_ocr_availability()
    ocr_status = "available" if ocr_info["available"] else "unavailable_tesseract_missing"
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
            "url_scanner": "available",
        },
    )
