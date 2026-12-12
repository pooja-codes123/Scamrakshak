"""Screenshot OCR analysis service for ScamRakshak."""

from app.ocr.image_validator import validate_image_bytes
from app.ocr.tesseract_ocr import extract_text_from_image
from app.schemas.responses import ScreenshotScanResponse
from app.services.message_analysis_service import analyze_message


def analyze_screenshot(raw_bytes: bytes, declared_content_type: str | None = None, language: str = "auto") -> ScreenshotScanResponse:
    validated = validate_image_bytes(raw_bytes=raw_bytes, declared_content_type=declared_content_type)
    ocr_result = extract_text_from_image(validated_image=validated, requested_language=language)

    if not ocr_result.extracted_text:
        return ScreenshotScanResponse(
            success=True,
            scan_type="screenshot",
            text="",
            extracted_text="",
            ocr_text="",
            ocr_status="no_text_detected",
            ocr_languages_used=ocr_result.languages_used,
            risk_score=None,
            risk_level=None,
            summary="No readable text was detected in this screenshot.",
            detected_indicators=[],
            highlighted_phrases=[],
            safety_recommendations=[
                "Try uploading a clearer, uncropped screenshot of the message if text was missed.",
                "You can also copy and paste the suspicious text directly into the Message Scanner.",
            ],
            language=language if language in {"en", "hi", "gu"} else "en",
            model_status={"ocr_engine": "tesseract", "ocr_status": "no_text_detected", "languages_used": ocr_result.languages_used},
            limitations=f"{ocr_result.limitations} No text was extracted, so no scam risk score was calculated.",
        )

    analysis = analyze_message(text=ocr_result.extracted_text, language=language, source="screenshot", scan_type="screenshot")
    combined_limitations = f"{ocr_result.limitations} {analysis.limitations or ''}".strip()
    model_status_dict = dict(analysis.model_status) if isinstance(analysis.model_status, dict) else {}
    model_status_dict.update({"ocr_engine": "tesseract", "ocr_status": ocr_result.ocr_status, "ocr_languages_used": ocr_result.languages_used})

    return ScreenshotScanResponse(
        success=True,
        scan_type="screenshot",
        text=analysis.text,
        extracted_text=ocr_result.extracted_text,
        ocr_text=ocr_result.extracted_text,
        ocr_status=ocr_result.ocr_status,
        ocr_languages_used=ocr_result.languages_used,
        risk_score=analysis.risk_score,
        risk_level=analysis.risk_level,
        classification=analysis.classification,
        category=analysis.category,
        summary=analysis.summary,
        detected_indicators=analysis.detected_indicators,
        highlighted_phrases=analysis.highlighted_phrases,
        explanation=analysis.explanation,
        safety_recommendations=analysis.safety_recommendations,
        language=analysis.language,
        detected_language=analysis.detected_language,
        model_status=model_status_dict,
        limitations=combined_limitations,
    )
