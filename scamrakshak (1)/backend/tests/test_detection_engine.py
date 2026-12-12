"""Automated tests for ScamRakshak Step 2: Detection Intelligence Engine."""

from pathlib import Path
import time

from fastapi.testclient import TestClient

from app.detection.ml_classifier import DEFAULT_MODEL_PATH, ScamMLClassifier
from app.detection.risk_engine import calculate_risk_assessment
from app.detection.rules import RuleMatch
from app.main import app
from app.services.message_analysis_service import analyze_message

client = TestClient(app)


def test_rule_engine_detects_otp_and_fake_kyc_scam() -> None:
    text = "Dear customer, your SBI account will be blocked today. Update KYC immediately at sbi-kyc-update.in/verify and share the OTP you receive."
    res = analyze_message(text=text, language="auto", source="sms")
    assert res.risk_score >= 70
    assert res.risk_level == "high"
    for item in res.highlighted_phrases:
        assert (item if isinstance(item, str) else item.phrase) in text


def test_rule_engine_detects_upi_payment_trap() -> None:
    res = analyze_message(text="Payment request of ₹4,999 from Rahul S. Enter your UPI PIN to receive the money in your account.", language="en", source="sms")
    assert res.risk_level in {"medium", "high"}


def test_rule_engine_detects_fake_reward_message() -> None:
    res = analyze_message(text="Congratulations! You have won a bumper prize of Rs 10 lakh in KBC lottery. Claim your prize now.", language="en", source="whatsapp")
    assert res.risk_level in {"medium", "high"}


def test_legitimate_and_educational_messages_score_low() -> None:
    legit = analyze_message(text="Hey, are we still meeting at 1:30 pm near the college canteen for lunch?", language="en", source="whatsapp")
    assert legit.risk_level == "low"
    edu = analyze_message(text="Scam Alert: Banks never ask for your OTP, UPI PIN, or password. Never share your OTP with anyone. Report fraud at 1930.", language="en", source="whatsapp")
    assert edu.risk_level == "low"


def test_hindi_gujarati_hinglish_detection() -> None:
    hi = analyze_message(text="प्रिय ग्राहक, आपका बैंक खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें और अपना ओटीपी बताएं।", language="auto", source="sms")
    assert hi.detected_language == "hi" and hi.risk_level == "high"
    gu = analyze_message(text="પ્રિય ગ્રાહક, તમારું બેંક ખાતું આજે બંધ થઈ જશે. તરત જ KYC અપડેટ કરો અને તમારો ઓટીપી આપો.", language="auto", source="sms")
    assert gu.detected_language == "gu" and gu.risk_level == "high"
    hing = analyze_message(text="Aapka bank khata aaj band ho jayega. Turant KYC update karo aur apna OTP batao.", language="auto", source="whatsapp")
    assert hing.detected_language == "hinglish" and hing.risk_level == "high"


def test_risk_engine_deduplication_bounds_and_determinism() -> None:
    m = RuleMatch("fake_job_offer", "Fake Job", "medium", 35, "earn 5000 daily", "t", "d", "p")
    r1 = calculate_risk_assessment(rule_matches=[m], ml_prediction=None)
    r2 = calculate_risk_assessment(rule_matches=[m, m], ml_prediction=None)
    assert r1.risk_score == r2.risk_score and 30 <= r1.risk_score <= 69


def test_ml_classifier_loads_and_handles_missing_safely(tmp_path: Path) -> None:
    loaded = ScamMLClassifier(model_path=DEFAULT_MODEL_PATH)
    assert loaded.is_available is True
    missing = ScamMLClassifier(model_path=tmp_path / "missing.joblib")
    assert missing.is_available is False
    res = analyze_message(text="Your SBI account will be blocked today. Share the OTP immediately.", classifier=missing)
    assert res.risk_level == "high"
