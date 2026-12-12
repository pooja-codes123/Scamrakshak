"""
Pydantic response schemas aligned with the ScamRakshak React frontend.
"""

from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, Field

RiskLevel = Literal["low", "medium", "high"]
UrlVerificationStatus = Literal[
    "known_malicious",
    "suspicious",
    "no_known_threat",
    "unable_to_verify",
]


class HealthResponse(BaseModel):
    """Response returned by GET /api/v1/health."""

    success: bool = Field(default=True, description="Indicates whether the health check succeeded.")
    status: str = Field(default="healthy", description="Overall backend health status.")
    application_name: str = Field(..., description="Application display name.")
    version: str = Field(..., description="Current backend API version.")
    model_status: Optional[str] = Field(
        default="not_loaded",
        description="Optional status of ML detection models.",
    )
    services: dict[str, str] = Field(
        default_factory=dict,
        description="High-level availability status for core backend modules.",
    )


class ErrorResponse(BaseModel):
    """Structured error response compatible with frontend/src/api/client.js."""

    success: bool = Field(default=False, description="Always false when a request fails.")
    error: str = Field(..., description="Human-readable error summary.")
    detail: Optional[Any] = Field(default=None, description="Optional validation details.")


class HighlightedPhrase(BaseModel):
    """Suspicious phrase within the analyzed text."""

    phrase: str = Field(..., description="Exact substring matched in the message.")
    severity: RiskLevel = Field(default="high", description="Severity level.")
    reason: Optional[str] = Field(default=None, description="Explanation for the phrase.")


class DetectedIndicator(BaseModel):
    """Individual fraud warning sign detected in a message or screenshot."""

    title: str = Field(..., description="Short indicator heading.")
    description: Optional[str] = Field(default=None, description="Indicator explanation.")
    severity: Optional[RiskLevel] = Field(default=None, description="Indicator severity.")
    phrase: Optional[str] = Field(default=None, description="Matching phrase in submitted text.")


class ScanExplanation(BaseModel):
    """Structured explanation combining AI classifier and deterministic rules."""

    ai_explanation: Optional[str] = Field(default=None, description="AI layer explanation.")
    rule_explanation: Optional[str] = Field(default=None, description="Rule engine explanation.")
    summary: Optional[str] = Field(default=None, description="Combined summary.")


class MessageScanResponse(BaseModel):
    """Response contract for POST /api/v1/scan/message."""

    success: bool = Field(default=True)
    scan_type: Literal["message", "screenshot"] = Field(default="message")
    text: Optional[str] = Field(default=None)
    risk_score: Optional[int] = Field(default=None, ge=0, le=100)
    risk_level: Optional[RiskLevel] = Field(default=None)
    classification: Optional[str] = Field(default=None)
    category: Optional[str] = Field(default=None)
    summary: Optional[str] = Field(default=None)
    detected_indicators: list[Union[DetectedIndicator, str]] = Field(default_factory=list)
    highlighted_phrases: list[Union[HighlightedPhrase, str]] = Field(default_factory=list)
    explanation: Optional[Union[ScanExplanation, str]] = Field(default=None)
    safety_recommendations: list[str] = Field(default_factory=list)
    language: Optional[str] = Field(default=None)
    detected_language: Optional[str] = Field(default=None)
    model_status: Optional[Union[str, dict[str, Any]]] = Field(default=None)
    limitations: Optional[str] = Field(default=None)


class ScreenshotScanResponse(MessageScanResponse):
    """Response contract for POST /api/v1/scan/image."""

    scan_type: Literal["message", "screenshot"] = Field(default="screenshot")
    extracted_text: Optional[str] = Field(default=None)
    ocr_text: Optional[str] = Field(default=None)
    ocr_status: Optional[Literal["completed", "no_text_detected", "failed"]] = Field(default=None)
    ocr_languages_used: Optional[list[str]] = Field(default=None)


class UrlIndicator(BaseModel):
    """Single structural or heuristic signal observed in an inspected URL."""

    label: str = Field(...)
    value: Optional[str] = Field(default=None)


class ThreatIntelEntry(BaseModel):
    """Result from a threat-intelligence source such as URLhaus."""

    provider: str = Field(...)
    status: str = Field(...)


class UrlScanResponse(BaseModel):
    """Response contract for POST /api/v1/scan/url."""

    success: bool = Field(default=True)
    original_url: Optional[str] = Field(default=None)
    normalized_url: Optional[str] = Field(default=None)
    hostname: Optional[str] = Field(default=None)
    verification_status: UrlVerificationStatus = Field(...)
    risk_score: Optional[int] = Field(default=None, ge=0, le=100)
    risk_level: Optional[RiskLevel] = Field(default=None)
    category: Optional[str] = Field(default=None)
    summary: Optional[str] = Field(default=None)
    url_indicators: list[Union[UrlIndicator, str]] = Field(default_factory=list)
    threat_intel: list[Union[ThreatIntelEntry, str]] = Field(default_factory=list)
    explanation: Optional[Union[ScanExplanation, str]] = Field(default=None)
    safety_recommendations: list[str] = Field(default_factory=list)
    model_status: Optional[Union[str, dict[str, Any]]] = Field(default=None)
    limitations: Optional[str] = Field(default=None)
