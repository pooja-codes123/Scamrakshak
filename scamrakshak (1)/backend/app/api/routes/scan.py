"""Scanner API routes for ScamRakshak (Message, Screenshot OCR, and URL Scanners)."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.ocr.image_validator import ImageValidationError
from app.ocr.tesseract_ocr import OcrEngineError
from app.schemas.requests import MAX_IMAGE_BYTES, LanguageCode, MessageScanRequest, UrlScanRequest
from app.schemas.responses import MessageScanResponse, ScreenshotScanResponse, UrlScanResponse
from app.security import log_scan_event
from app.services.message_analysis_service import analyze_message
from app.services.screenshot_analysis_service import analyze_screenshot
from app.services.url_analysis_service import analyze_url
from app.threat_intelligence.url_analyzer import UnsafeUrlError

router = APIRouter(prefix="/scan", tags=["Scanners"])


@router.post(
    "/message",
    response_model=MessageScanResponse,
    summary="Analyze a suspicious SMS, WhatsApp message, email, or edited OCR text",
)
def scan_message(payload: MessageScanRequest) -> MessageScanResponse:
    scan_type = "screenshot" if payload.source == "screenshot" else "message"
    result = analyze_message(
        text=payload.text,
        language=payload.language,
        source=payload.source,
        scan_type=scan_type,
    )
    log_scan_event(
        scan_type=scan_type,
        outcome=result.risk_level or "unknown",
        language=result.detected_language or payload.language,
        status_code=200,
    )
    return result


@router.post(
    "/image",
    response_model=ScreenshotScanResponse,
    summary="Extract text from a screenshot via OCR and analyze it for scams",
)
async def scan_image(
    file: UploadFile = File(..., description="Screenshot image (PNG, JPG, or WebP, max 10 MB)"),
    language: LanguageCode = Form(default="auto", description="Requested OCR and explanation language."),
) -> ScreenshotScanResponse:
    try:
        raw_bytes = await file.read(MAX_IMAGE_BYTES + 1)
    finally:
        await file.close()

    if len(raw_bytes) > MAX_IMAGE_BYTES:
        log_scan_event(scan_type="screenshot", outcome="rejected_oversize", language=language, status_code=413)
        raise HTTPException(
            status_code=413,
            detail="Uploaded image exceeds the maximum allowed size of 10 MB.",
        )

    try:
        result = analyze_screenshot(
            raw_bytes=raw_bytes,
            declared_content_type=file.content_type,
            language=language,
        )
        log_scan_event(
            scan_type="screenshot",
            outcome=result.risk_level or result.ocr_status or "completed",
            language=result.detected_language or language,
            status_code=200,
        )
        return result
    except ImageValidationError as exc:
        log_scan_event(scan_type="screenshot", outcome="rejected_image", language=language, status_code=exc.status_code)
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
    except OcrEngineError as exc:
        log_scan_event(scan_type="screenshot", outcome="ocr_unavailable", language=language, status_code=exc.status_code)
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.post(
    "/url",
    response_model=UrlScanResponse,
    summary="Inspect a suspicious website URL safely without opening it",
)
def scan_url(payload: UrlScanRequest) -> UrlScanResponse:
    try:
        result = analyze_url(payload.url)
        log_scan_event(scan_type="url", outcome=result.verification_status, language="en", status_code=200)
        return result
    except UnsafeUrlError as exc:
        log_scan_event(scan_type="url", outcome="rejected_unsafe_url", language="en", status_code=422)
        raise HTTPException(status_code=422, detail=str(exc)) from exc