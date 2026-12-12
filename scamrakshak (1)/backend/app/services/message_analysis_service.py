"""Reusable message analysis service for ScamRakshak."""

from typing import Literal, Optional

from app.detection.explanations import build_explanations
from app.detection.ml_classifier import ScamMLClassifier, get_ml_classifier
from app.detection.preprocessing import preprocess_message
from app.detection.risk_engine import calculate_risk_assessment
from app.detection.rules import run_rule_engine
from app.schemas.responses import MessageScanResponse


def analyze_message(
    text: str,
    language: str = "auto",
    source: str = "other",
    scan_type: Literal["message", "screenshot"] = "message",
    url_evidence_signals: Optional[list[dict[str, object]]] = None,
    classifier: Optional[ScamMLClassifier] = None,
) -> MessageScanResponse:
    pre = preprocess_message(text=text, requested_language=language)
    rule_matches = run_rule_engine(pre)
    ml_model = classifier if classifier is not None else get_ml_classifier()
    ml_prediction = ml_model.predict(text=pre.normalized_text, detected_language=pre.detected_language)
    assessment = calculate_risk_assessment(
        rule_matches=rule_matches,
        ml_prediction=ml_prediction,
        is_educational_context=pre.is_educational_context,
        url_evidence_signals=url_evidence_signals,
    )
    explained = build_explanations(pre=pre, rule_matches=rule_matches, ml_prediction=ml_prediction, assessment=assessment)

    return MessageScanResponse(
        success=True,
        scan_type=scan_type,
        text=pre.original_text,
        risk_score=assessment.risk_score,
        risk_level=assessment.risk_level,
        classification=explained["classification"],
        category=explained["category"],
        summary=explained["summary"],
        detected_indicators=explained["detected_indicators"],
        highlighted_phrases=explained["highlighted_phrases"],
        explanation=explained["explanation"],
        safety_recommendations=explained["safety_recommendations"],
        language=pre.response_language,
        detected_language=pre.detected_language,
        model_status={"ml_status": ml_prediction.status, "ml_available": ml_prediction.available, "rule_engine": "active", "source": source},
        limitations=explained["limitations"],
    )
