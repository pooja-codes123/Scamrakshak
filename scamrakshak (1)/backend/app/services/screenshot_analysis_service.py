"""Screenshot OCR analysis service for ScamRakshak."""

import re

from app.ocr.image_validator import validate_image_bytes
from app.ocr.tesseract_ocr import extract_text_from_image
from app.schemas.responses import ScreenshotScanResponse
from app.services.message_analysis_service import analyze_message

_READABLE_CHARS_RE = re.compile(r"[A-Za-z0-9\u0900-\u097F\u0A80-\u0AFF]")

_NO_TEXT_COPY: dict[str, dict[str, object]] = {
    "en": {
        "summary": "No readable text was detected in this screenshot.",
        "recommendations": [
            "Try uploading a clearer, uncropped screenshot of the message if text was missed.",
            "You can also copy and paste the suspicious text directly into the Message Scanner.",
        ],
        "note": "No readable message text was extracted, so no scam risk score was calculated.",
    },
    "hi": {
        "summary": "इस स्क्रीनशॉट में कोई पढ़ने योग्य टेक्स्ट नहीं मिला।",
        "recommendations": [
            "यदि टेक्स्ट छूट गया हो, तो संदेश का अधिक स्पष्ट और बिना कटा हुआ स्क्रीनशॉट अपलोड करें।",
            "आप संदिग्ध संदेश को सीधे 'Message Scanner' में कॉपी-पेस्ट करके भी जांच सकते हैं।",
        ],
        "note": "कोई पढ़ने योग्य टेक्स्ट नहीं निकाला जा सका, इसलिए कोई जोखिम स्कोर नहीं बनाया गया।",
    },
    "gu": {
        "summary": "આ સ્ક્રીનશૉટમાં કોઈ વાંચી શકાય તેવું લખાણ મળ્યું નથી.",
        "recommendations": [
            "જો લખાણ ચૂકી ગયું હોય, તો સંદેશનો વધુ સ્પષ્ટ અને પૂરો સ્ક્રીનશૉટ અપલોડ કરો.",
            "તમે શંકાસ્પદ સંદેશને સીધો 'Message Scanner' માં કૉપી-પેસ્ટ કરીને પણ તપાસી શકો છો.",
        ],
        "note": "કોઈ વાંચી શકાય તેવું લખાણ મળ્યું ન હોવાથી જોખમ સ્કોર ગણવામાં આવ્યો નથી.",
    },
}


def analyze_screenshot(
    raw_bytes: bytes, declared_content_type: str | None = None, language: str = "auto"
) -> ScreenshotScanResponse:
    validated = validate_image_bytes(
        raw_bytes=raw_bytes, declared_content_type=declared_content_type
    )
    ocr_result = extract_text_from_image(
        validated_image=validated, requested_language=language
    )

    readable_count = len(_READABLE_CHARS_RE.findall(ocr_result.extracted_text))
    if not ocr_result.extracted_text or readable_count < 3:
        resp_lang = language if language in {"en", "hi", "gu"} else "en"
        copy = _NO_TEXT_COPY[resp_lang]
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
            summary=str(copy["summary"]),
            detected_indicators=[],
            highlighted_phrases=[],
            safety_recommendations=list(copy["recommendations"]),
            language=resp_lang,
            model_status={
                "ocr_engine": "tesseract",
                "ocr_status": "no_text_detected",
                "languages_used": ocr_result.languages_used,
            },
            limitations=f"{ocr_result.limitations} {copy['note']}".strip(),
        )

    analysis = analyze_message(
        text=ocr_result.extracted_text,
        language=language,
        source="screenshot",
        scan_type="screenshot",
    )
    combined_limitations = f"{ocr_result.limitations} {analysis.limitations or ''}".strip()
    model_status_dict = (
        dict(analysis.model_status) if isinstance(analysis.model_status, dict) else {}
    )
    model_status_dict.update(
        {
            "ocr_engine": "tesseract",
            "ocr_status": ocr_result.ocr_status,
            "ocr_languages_used": ocr_result.languages_used,
        }
    )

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