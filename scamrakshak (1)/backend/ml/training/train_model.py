"""
Training and evaluation script for ScamRakshak's lightweight TF-IDF + Logistic Regression
classifier, plus evaluation on the small internal Indian scam demonstration benchmark.
"""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

import joblib
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.detection.ml_classifier import ScamMLClassifier  # noqa: E402
from app.services.message_analysis_service import analyze_message  # noqa: E402

ML_DIR = BACKEND_ROOT / "ml"
DATA_CSV = ML_DIR / "data" / "sms_spam_collection.csv"
INDIAN_BENCHMARK_CSV = ML_DIR / "data" / "indian_scam_benchmark.csv"
MODELS_DIR = ML_DIR / "models"
MODEL_PATH = MODELS_DIR / "scam_text_classifier.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"


def load_deduplicated_dataset(csv_path: Path = DATA_CSV) -> tuple[list[str], list[int], int]:
    """Load CSV and remove exact/casefolded duplicate texts before splitting to prevent leakage."""
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {csv_path}. Run prepare_dataset.py first."
        )
    texts: list[str] = []
    labels: list[int] = []
    seen_texts: set[str] = set()
    duplicates_removed = 0

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_label = (row.get("label") or "").strip().lower()
            raw_text = " ".join((row.get("text") or "").split())
            if not raw_text:
                continue

            key = raw_text.casefold()
            if key in seen_texts:
                duplicates_removed += 1
                continue

            if raw_label in {"spam", "scam", "1"}:
                seen_texts.add(key)
                texts.append(raw_text)
                labels.append(1)
            elif raw_label in {"ham", "legit", "0"}:
                seen_texts.add(key)
                texts.append(raw_text)
                labels.append(0)

    if len(texts) < 20:
        raise ValueError("Dataset contains too few unique samples to train.")
    return texts, labels, duplicates_removed


def build_pipeline(c_value: float = 2.0) -> Pipeline:
    features = FeatureUnion(
        transformer_list=[
            (
                "word_tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                    min_df=2,
                    max_features=15000,
                ),
            ),
            (
                "char_tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    sublinear_tf=True,
                    min_df=3,
                    max_features=20000,
                ),
            ),
        ]
    )
    classifier = LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        C=c_value,
        random_state=42,
    )
    return Pipeline(steps=[("features", features), ("classifier", classifier)])


def _compute_metrics(y_true: list[int], y_pred: list[int], y_prob: list[float]) -> dict[str, Any]:
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist()
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "confusion_matrix": {"labels": ["ham(0)", "spam(1)"], "matrix": cm},
    }


def evaluate_indian_benchmark(model_path: Path = MODEL_PATH) -> dict[str, Any]:
    """Evaluate the hybrid engine on the small 28-sample internal demonstration benchmark."""
    if not INDIAN_BENCHMARK_CSV.exists():
        return {"available": False}

    classifier = ScamMLClassifier(model_path=model_path)
    per_lang: dict[str, dict[str, int]] = {}

    with INDIAN_BENCHMARK_CSV.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lang = (row.get("language") or "en").strip().lower()
            expected = (row.get("expected_label") or "").strip().lower()
            text = (row.get("text") or "").strip()
            if not text or expected not in {"scam", "legit"}:
                continue

            res = analyze_message(text=text, language="auto", source="sms", classifier=classifier)
            predicted_scam = res.risk_level in {"medium", "high"}
            expected_scam = expected == "scam"

            bucket = per_lang.setdefault(lang, {"total": 0, "correct": 0, "ml_used": 0})
            bucket["total"] += 1
            if predicted_scam == expected_scam:
                bucket["correct"] += 1
            if isinstance(res.model_status, dict) and res.model_status.get("ml_status") == "available":
                bucket["ml_used"] += 1

    summary: dict[str, Any] = {}
    total_all = sum(v["total"] for v in per_lang.values())
    correct_all = sum(v["correct"] for v in per_lang.values())
    for lang, stats in per_lang.items():
        summary[lang] = {
            **stats,
            "accuracy": round(stats["correct"] / stats["total"], 4) if stats["total"] else 0.0,
        }

    return {
        "available": True,
        "dataset": "ml/data/indian_scam_benchmark.csv",
        "benchmark_scope": "small_internal_demonstration_benchmark",
        "total_samples": total_all,
        "overall_hybrid_accuracy": round(correct_all / total_all, 4) if total_all else 0.0,
        "by_language": summary,
        "note": (
            "Small 28-sample internal demonstration benchmark (not proof of broad real-world accuracy). "
            "English uses ML + rules; Hindi, Gujarati, and Hinglish use rules only."
        ),
    }


def train_and_evaluate(csv_path: Path = DATA_CSV) -> dict[str, Any]:
    texts, labels, duplicates_removed = load_deduplicated_dataset(csv_path)

    # 70% train, 15% validation, 15% held-out test (stratified, zero duplicate overlap)
    x_train, x_temp, y_train, y_temp = train_test_split(
        texts, labels, test_size=0.30, random_state=42, stratify=labels
    )
    x_val, x_test, y_val, y_test = train_test_split(
        x_temp, y_temp, test_size=0.50, random_state=42, stratify=y_temp
    )

    best_c = 1.0
    best_val_f1 = -1.0
    best_val_metrics: dict[str, Any] = {}

    for candidate_c in (0.5, 1.0, 2.0, 4.0):
        candidate_pipe = build_pipeline(c_value=candidate_c)
        candidate_pipe.fit(x_train, y_train)
        val_pred = candidate_pipe.predict(x_val)
        val_prob = candidate_pipe.predict_proba(x_val)[:, 1]
        val_metrics = _compute_metrics(y_val, val_pred.tolist(), val_prob.tolist())
        if val_metrics["f1_score"] > best_val_f1:
            best_val_f1 = val_metrics["f1_score"]
            best_c = candidate_c
            best_val_metrics = val_metrics

    final_pipeline = build_pipeline(c_value=best_c)
    final_pipeline.fit(x_train + x_val, y_train + y_val)

    y_pred = final_pipeline.predict(x_test)
    y_prob = final_pipeline.predict_proba(x_test)[:, 1]
    test_metrics = _compute_metrics(y_test, y_pred.tolist(), y_prob.tolist())

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_pipeline, MODEL_PATH)

    indian_eval = evaluate_indian_benchmark(MODEL_PATH)

    metadata: dict[str, Any] = {
        "model_name": "ScamRakshak TF-IDF (word+char) + LogisticRegression",
        "scikit_learn_version": sklearn.__version__,
        "selected_C": best_c,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "name": "UCI SMS Spam Collection Dataset (Deduplicated)",
            "source_url": "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
            "doi": "10.24432/C5CC84",
            "license": "CC BY 4.0",
            "unique_samples": len(texts),
            "duplicates_removed_before_split": duplicates_removed,
            "train_samples": len(x_train),
            "validation_samples": len(x_val),
            "test_samples": len(x_test),
            "languages_covered_in_dataset": ["en"],
        },
        "limitations": (
            "ML classifier is trained on deduplicated English SMS spam/ham messages (UCI SMS Spam Collection). "
            "It is intentionally skipped for Hindi, Gujarati, and unvalidated Hinglish, and does not by itself "
            "represent Indian UPI/KYC/digital-arrest scams; ScamRakshak relies on deterministic multilingual fraud rules."
        ),
        "validation_metrics_at_selection": best_val_metrics,
        "evaluation_metrics_on_held_out_test_split": test_metrics,
        "indian_scam_benchmark_evaluation": indian_eval,
    }
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print("Held-out deduplicated UCI test metrics:")
    print(json.dumps(test_metrics, indent=2))
    print("\nIndian scam demonstration benchmark evaluation (28 samples):")
    print(json.dumps(indian_eval, indent=2))
    print("\n" + classification_report(y_test, y_pred, target_names=["ham", "spam"]))
    return metadata


if __name__ == "__main__":
    train_and_evaluate()