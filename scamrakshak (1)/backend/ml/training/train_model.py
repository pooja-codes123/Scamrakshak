"""
Training and evaluation script for ScamRakshak's lightweight TF-IDF + Logistic Regression
scam/spam text classifier.
"""

import csv
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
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

ML_DIR = Path(__file__).resolve().parent.parent
DATA_CSV = ML_DIR / "data" / "sms_spam_collection.csv"
MODELS_DIR = ML_DIR / "models"
MODEL_PATH = MODELS_DIR / "scam_text_classifier.joblib"
METADATA_PATH = MODELS_DIR / "model_metadata.json"


def load_dataset(csv_path: Path = DATA_CSV) -> tuple[list[str], list[int]]:
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_path}. Run prepare_dataset.py first.")
    texts: list[str] = []
    labels: list[int] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_label = (row.get("label") or "").strip().lower()
            raw_text = (row.get("text") or "").strip()
            if raw_label in {"spam", "scam", "1"} and raw_text:
                texts.append(raw_text)
                labels.append(1)
            elif raw_label in {"ham", "legit", "0"} and raw_text:
                texts.append(raw_text)
                labels.append(0)
    if len(texts) < 20:
        raise ValueError("Dataset contains too few valid samples to train.")
    return texts, labels


def build_pipeline() -> Pipeline:
    features = FeatureUnion(
        transformer_list=[
            ("word_tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_features=15000)),
            ("char_tfidf", TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=3, max_features=20000)),
        ]
    )
    classifier = LogisticRegression(max_iter=1000, class_weight="balanced", C=2.0, random_state=42)
    return Pipeline(steps=[("features", features), ("classifier", classifier)])


def train_and_evaluate(csv_path: Path = DATA_CSV) -> dict[str, Any]:
    texts, labels = load_dataset(csv_path)
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.20, random_state=42, stratify=labels
    )
    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    y_pred = pipeline.predict(x_test)
    y_prob = pipeline.predict_proba(x_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred).tolist()
    metrics: dict[str, Any] = {
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix": {"labels": ["ham(0)", "spam(1)"], "matrix": cm},
    }
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    metadata: dict[str, Any] = {
        "model_name": "ScamRakshak TF-IDF (word+char) + LogisticRegression",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "name": "UCI SMS Spam Collection Dataset",
            "source_url": "https://archive.ics.uci.edu/dataset/228/sms+spam+collection",
            "doi": "10.24432/C5CC84",
            "license": "CC BY 4.0",
            "total_samples": len(texts),
            "train_samples": len(x_train),
            "test_samples": len(x_test),
            "languages_covered_in_dataset": ["en"],
        },
        "limitations": (
            "Trained on English SMS spam/ham messages (UCI SMS Spam Collection). "
            "Does not cover Hindi, Gujarati, or India-specific banking/UPI scams on its own; "
            "combined with deterministic multilingual rules in ScamRakshak."
        ),
        "evaluation_metrics_on_held_out_test_split": metrics,
    }
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(json.dumps(metrics, indent=2))
    print(classification_report(y_test, y_pred, target_names=["ham", "spam"]))
    return metadata


if __name__ == "__main__":
    train_and_evaluate()
