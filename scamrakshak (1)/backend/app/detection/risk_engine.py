"""
Deterministic, explainable Risk Scoring Engine for ScamRakshak.

Scoring Methodology:
1. Deduplicate rule matches by `rule_id`.
2. Sort matched rules by weight descending.
3. Prevent double-counting the same evidence: if a lower-weight secondary rule's
   matched phrase overlaps (>= 70% containment) a higher-weight matched phrase,
   its scoring contribution is attenuated to 0.25x instead of full weight.
4. Apply diminishing weights to successive independent rules: 1.0, 0.85, 0.70, 0.55.
5. Apply combo escalation when credential/arrest demands co-occur with urgency/lure signals.
6. Blend applicable English ML classifier signal (-4 to +32 points).
7. Cap educational/awareness messages without high-risk triggers or suspicious links to <= 22.
8. Clamp final score to [0, 100] and map to Low (0-29), Medium (30-69), High (70-100).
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


def _is_overlapping_evidence(phrase: str, stronger_phrases: list[str]) -> bool:
    p = phrase.strip().lower()
    if not p:
        return False
    for stronger in stronger_phrases:
        s = stronger.strip().lower()
        if not s:
            continue
        if p in s or s in p:
            return True
    return False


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
    accepted_phrases: list[str] = []
    independent_idx = 0

    for match in sorted_rules:
        if independent_idx > 0 and _is_overlapping_evidence(match.phrase, accepted_phrases):
            # Attenuate overlapping secondary rule so the same phrase is not counted twice
            raw_rule_points += match.weight * 0.25
        else:
            factor = multipliers[independent_idx] if independent_idx < len(multipliers) else 0.55
            raw_rule_points += match.weight * factor
            accepted_phrases.append(match.phrase)
            independent_idx += 1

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
    if (
        is_educational_context
        and not has_high_rule
        and "suspicious_link_or_remote_app" not in seen_ids
    ):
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