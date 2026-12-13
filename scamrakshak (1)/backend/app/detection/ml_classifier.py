"""
Lightweight ML classifier wrapper for ScamRakshak (TF-IDF + Logistic Regression).
"""

from dataclasses import dataclass
from functools import lru_cache
import json
from pathlib import Path
from typing import Any, Optional

import joblib

DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "ml"
    / "models"
    / "scam_text_classifier.joblib"
)
DEFAULT_METADATA_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "ml"
    / "models"
    / "model_metadata.json"
)


@dataclass(frozen=True)
class MLPrediction:
    available: bool
    applicable: bool
    status: str
    spam_probability: Optional[float] = None
    predicted_label: Optional[str] = None
    note: Optional[str] = None


class ScamMLClassifier:
    def __init__(
        self,
        model_path: Path = DEFAULT_MODEL_PATH,
        metadata_path: Path = DEFAULT_METADATA_PATH,
    ) -> None:
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self._pipeline: Any = None
        self._metadata: dict[str, Any] = {}
        self.load_error: Optional[str] = None
        self._load()

    def _load(self) -> None:
        if not self.model_path.exists():
            self.load_error = "Trained ML model artifact not found."
            self._pipeline = None
            return
        try:
            loaded = joblib.load(self.model_path)
            if not hasattr(loaded, "predict_proba"):
                self.load_error = "Loaded model artifact does not support probability output."
                self._pipeline = None
                return
            self._pipeline = loaded
            self.load_error = None
        except Exception:
            self.load_error = "Failed to load ML model artifact safely."
            self._pipeline = None

        if self.metadata_path.exists():
            try:
                self._metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            except Exception:
                self._metadata = {}

    @property
    def is_available(self) -> bool:
        return self._pipeline is not None

    @property
    def status_label(self) -> str:
        return "loaded" if self.is_available else "not_loaded"

    def predict(self, text: str, detected_language: str = "en") -> MLPrediction:
        if not isinstance(text, str) or not text.strip():
            return MLPrediction(
                available=self.is_available,
                applicable=False,
                status="invalid_input",
                note="Empty or non-string input was not sent to the ML classifier.",
            )
        if not self.is_available:
            return MLPrediction(
                available=False,
                applicable=False,
                status="unavailable",
                note=self.load_error or "ML classifier is unavailable; using rule-based engine only.",
            )
        if detected_language in {"hi", "gu"}:
            return MLPrediction(
                available=True,
                applicable=False,
                status="skipped_non_latin",
                note="ML model was trained on English SMS data and is skipped for Devanagari/Gujarati scripts.",
            )
        if detected_language == "hinglish":
            return MLPrediction(
                available=True,
                applicable=False,
                status="skipped_hinglish_unvalidated",
                note="English-trained ML classifier is skipped for Romanized Hinglish because it is not validated on Hinglish; Hinglish fraud rules handle detection.",
            )
        try:
            probs = self._pipeline.predict_proba([text.strip()])[0]
            spam_prob = float(probs[1])
            label = "suspicious" if spam_prob >= 0.5 else "benign"
            return MLPrediction(
                available=True,
                applicable=True,
                status="available",
                spam_probability=round(spam_prob, 4),
                predicted_label=label,
                note="English TF-IDF + Logistic Regression prediction completed.",
            )
        except Exception:
            return MLPrediction(
                available=False,
                applicable=False,
                status="unavailable",
                note="ML inference failed safely; falling back to rule-based engine.",
            )


@lru_cache(maxsize=1)
def get_ml_classifier() -> ScamMLClassifier:
    return ScamMLClassifier()