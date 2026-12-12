"""
Deterministic, explainable Risk Scoring Engine for ScamRakshak.
"""

from dataclasses import dataclass
from typing import Iterable, Optional

from app.detection.ml_classifier import MLPrediction
from app.detection.rules import RuleMatch

LOW_MAX = 29
MEDIUM_MAX = 69


@dataclass(frozen=True)
class RiskAssessment:
    risk_score: int
    risk_level: str
    rule_score: int
    ml_contribution: int
    primary_category: Optional[str]
    scoring_notes: str


def map_score_to_level(score: int) -> str:
    if score >= 70:
        return "high"
    if score >= 30:
        return "medium"
    return "low"


def calculate_risk_assessment(
    rule_matches: Iterable[RuleMatch],
    ml_prediction: Optional[MLPrediction] = None,
    is_educational_context: bool = False,
    url_evidence_signals: Optional[list[dict[str, object]]] = None,
) -> RiskAssessment:
    unique_rules: list[RuleMatch] = []
    seen_ids: set[str] = set()
    for match in rule_matches:
        if match.rule_id not in seen_ids:
            seen_ids.add(match.rule_id)
            unique_rules.append(match)

    sorted_rules = sorted(unique_rules, key=lambda m: m.weight, reverse=True)
    multipliers = (1.0, 0.85, 0.70)

    raw_rule_points = 0.0
    for idx, match in enumerate(sorted_rules):
        factor = multipliers[idx] if idx < len(multipliers) else 0.55
        raw_rule_points += match.weight * factor

    has_credential_or_arrest = bool(
        seen_ids
        & {
            "otp_pin_credential_request",
            "upi_payment_trap",
            "digital_arrest_impersonation",
        }
    )
    has_lure_or_pressure = bool(
        seen_ids
        & {
            "fake_kyc_account_block",
            "suspicious_link_or_remote_app",
            "urgency_pressure_language",
            "bank_or_gov_impersonation",
        }
    )
    if has_credential_or_arrest and has_lure_or_pressure:
        raw_rule_points += 16.0
    elif "fake_kyc_account_block" in seen_ids and "suspicious_link_or_remote_app" in seen_ids:
        raw_rule_points += 14.0

    if url_evidence_signals:
        for signal in url_evidence_signals:
            verdict = str(signal.get("verdict") or "").lower()
            if verdict == "known_malicious":
                raw_rule_points += 35.0
            elif verdict == "suspicious":
                raw_rule_points += 18.0

    rule_score = int(round(raw_rule_points))

    ml_contribution = 0
    if (
        ml_prediction is not None
        and ml_prediction.available
        and ml_prediction.applicable
        and ml_prediction.spam_probability is not None
    ):
        prob = ml_prediction.spam_probability
        if prob >= 0.85:
            ml_contribution = 32 if rule_score == 0 else 24
        elif prob >= 0.65:
            ml_contribution = 18
        elif prob >= 0.50:
            ml_contribution = 10
        elif prob < 0.20 and rule_score < 20:
            ml_contribution = -4

    combined = rule_score + ml_contribution

    has_high_rule = any(m.severity == "high" for m in unique_rules)
    if is_educational_context and not has_high_rule and "suspicious_link_or_remote_app" not in seen_ids:
        combined = min(combined, 22)

    final_score = max(0, min(100, int(round(combined))))
    risk_level = map_score_to_level(final_score)
    primary_category = sorted_rules[0].category if sorted_rules else None

    note_parts = [f"rule_score={min(100, rule_score)}"]
    if ml_prediction is None or not ml_prediction.available:
        note_parts.append("ml=unavailable")
    elif not ml_prediction.applicable:
        note_parts.append(f"ml={ml_prediction.status}")
    else:
        note_parts.append(f"ml_prob={ml_prediction.spam_probability}")

    return RiskAssessment(
        risk_score=final_score,
        risk_level=risk_level,
        rule_score=max(0, min(100, rule_score)),
        ml_contribution=ml_contribution,
        primary_category=primary_category,
        scoring_notes=", ".join(note_parts),
    )
