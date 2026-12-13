"""Automated tests for ScamRakshak Detection Intelligence Engine."""

import csv
import json
from pathlib import Path
import warnings

import sklearn

from app.detection.ml_classifier import DEFAULT_METADATA_PATH, DEFAULT_MODEL_PATH, ScamMLClassifier
from app.detection.risk_engine import calculate_risk_assessment
from app.detection.rules import RuleMatch
from app.services.message_analysis_service import analyze_message

BENCHMARK_CSV = (
    Path(__file__).resolve().parent.parent / "ml" / "data" / "indian_scam_benchmark.csv"
)


def test_rule_engine_detects_otp_and_fake_kyc_scam() -> None:
    text = "Dear customer, your SBI account will be blocked today. Update KYC immediately at sbi-kyc-update.in/verify and share the OTP you receive."
    res = analyze_message(text=text, language="auto", source="sms")
    assert res.risk_score >= 70
    assert res.risk_level == "high"
    for item in res.highlighted_phrases:
        assert (item if isinstance(item, str) else item.phrase) in text


def test_rule_engine_detects_upi_payment_trap() -> None:
    res = analyze_message(
        text="Payment request of ₹4,999 from Rahul S. Enter your UPI PIN to receive the money in your account.",
        language="en",
        source="sms",
    )
    assert res.risk_level in {"medium", "high"}


def test_rule_engine_detects_fake_reward_message() -> None:
    res = analyze_message(
        text="Congratulations! You have won a bumper prize of Rs 10 lakh in KBC lottery. Claim your prize now.",
        language="en",
        source="whatsapp",
    )
    assert res.risk_level in {"medium", "high"}


def test_rule_engine_detects_throwaway_tld_in_phishing_sms() -> None:
    res = analyze_message(
        text="Your India Post parcel is on hold. Pay Rs 25 customs fee at indiapost-redelivery.top/pay immediately.",
        language="en",
        source="sms",
    )
    assert res.risk_level in {"medium", "high"}


def test_legitimate_bank_alert_negation_and_educational_messages_score_low() -> None:
    legit_chat = analyze_message(
        text="Hey, are we still meeting at 1:30 pm near the college canteen for lunch?",
        language="en",
        source="whatsapp",
    )
    assert legit_chat.risk_level == "low"

    legit_bank_otp = analyze_message(
        text="INR 1,250.00 debited from SBI A/c XX4821. 482910 is your OTP. Never disclose this OTP to anyone, including bank staff.",
        language="en",
        source="sms",
    )
    assert legit_bank_otp.risk_level == "low"

    edu = analyze_message(
        text="Scam Alert: Banks never ask for your OTP, UPI PIN, or password. Never share your OTP with anyone. Report fraud at 1930.",
        language="en",
        source="whatsapp",
    )
    assert edu.risk_level == "low"

    hing_neg = analyze_message(
        text="Dhyan rakhein: apna OTP kisi ko bhi mat batao, bank kabhi OTP nahi maangta.",
        language="auto",
        source="whatsapp",
    )
    assert hing_neg.risk_level == "low"


def test_hindi_gujarati_hinglish_detection_and_ml_skip_policy() -> None:
    hi = analyze_message(
        text="प्रिय ग्राहक, आपका बैंक खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें और अपना ओटीपी बताएं।",
        language="auto",
        source="sms",
    )
    assert hi.detected_language == "hi" and hi.risk_level == "high"
    assert isinstance(hi.model_status, dict) and hi.model_status["ml_status"] == "skipped_non_latin"

    gu = analyze_message(
        text="પ્રિય ગ્રાહક, તમારું બેંક ખાતું આજે બંધ થઈ જશે. તરત જ KYC અપડેટ કરો અને તમારો ઓટીપી આપો.",
        language="auto",
        source="sms",
    )
    assert gu.detected_language == "gu" and gu.risk_level == "high"
    assert isinstance(gu.model_status, dict) and gu.model_status["ml_status"] == "skipped_non_latin"

    hing = analyze_message(
        text="Aapka bank khata aaj band ho jayega. Turant KYC update karo aur apna OTP batao.",
        language="auto",
        source="whatsapp",
    )
    assert hing.detected_language == "hinglish" and hing.risk_level == "high"
    assert isinstance(hing.model_status, dict)
    assert hing.model_status["ml_status"] == "skipped_hinglish_unvalidated"


def test_risk_engine_deduplication_overlap_attenuation_and_determinism() -> None:
    m = RuleMatch("fake_job_offer", "Fake Job", "medium", 35, "earn 5000 daily", "t", "d", "p")
    r1 = calculate_risk_assessment(rule_matches=[m], ml_prediction=None)
    r2 = calculate_risk_assessment(rule_matches=[m, m], ml_prediction=None)
    assert r1.risk_score == r2.risk_score and 30 <= r1.risk_score <= 69

    primary = RuleMatch(
        "fake_kyc_account_block",
        "Banking & Fake KYC",
        "high",
        30,
        "account will be blocked today",
        "t",
        "d",
        "p",
    )
    overlapping_secondary = RuleMatch(
        "urgency_pressure_language",
        "Urgency",
        "low",
        20,
        "will be blocked today",
        "t",
        "d",
        "p",
    )
    combined = calculate_risk_assessment(
        rule_matches=[primary, overlapping_secondary], ml_prediction=None
    )
    assert combined.rule_score == 35


def test_ml_artifact_loads_without_version_warning_and_matches_metadata() -> None:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        loaded = ScamMLClassifier(
            model_path=DEFAULT_MODEL_PATH,
            metadata_path=DEFAULT_METADATA_PATH,
        )
    assert loaded.is_available is True
    version_warnings = [w for w in caught if "InconsistentVersionWarning" in type(w.message).__name__]
    assert version_warnings == []

    metadata = json.loads(DEFAULT_METADATA_PATH.read_text(encoding="utf-8"))
    assert metadata["scikit_learn_version"] == sklearn.__version__


def test_ml_classifier_handles_missing_safely(tmp_path: Path) -> None:
    missing = ScamMLClassifier(model_path=tmp_path / "missing.joblib")
    assert missing.is_available is False
    res = analyze_message(
        text="Your SBI account will be blocked today. Share the OTP immediately.",
        classifier=missing,
    )
    assert res.risk_level == "high"


def test_indian_scam_demonstration_benchmark() -> None:
    assert BENCHMARK_CSV.exists()
    total = 0
    correct = 0
    with BENCHMARK_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            total += 1
            res = analyze_message(text=row["text"], language="auto", source="sms")
            predicted_scam = res.risk_level in {"medium", "high"}
            expected_scam = row["expected_label"].strip().lower() == "scam"
            if predicted_scam == expected_scam:
                correct += 1
    assert total == 28
    assert correct == total