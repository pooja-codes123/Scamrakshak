"""
Dataset preparation script for ScamRakshak Step 2 ML text classifier.
"""

import csv
import io
from pathlib import Path
import urllib.request
import zipfile

UCI_DATASET_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
)

ML_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ML_DIR / "data"
OUTPUT_CSV = DATA_DIR / "sms_spam_collection.csv"


def prepare_uci_dataset(force_download: bool = False) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if OUTPUT_CSV.exists() and not force_download:
        print(f"Dataset already present at {OUTPUT_CSV}")
        return OUTPUT_CSV

    print(f"Downloading UCI SMS Spam Collection from {UCI_DATASET_URL} ...")
    with urllib.request.urlopen(UCI_DATASET_URL, timeout=30) as response:
        archive_bytes = response.read()

    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zf:
        raw_text = zf.read("SMSSpamCollection").decode("utf-8", errors="replace")

    rows: list[tuple[str, str]] = []
    for line in raw_text.splitlines():
        if "\t" not in line:
            continue
        label, message = line.split("\t", 1)
        label = label.strip().lower()
        message = message.strip()
        if label in {"ham", "spam"} and message:
            rows.append((label, message))

    with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "text"])
        writer.writerows(rows)

    spam_count = sum(1 for label, _ in rows if label == "spam")
    ham_count = sum(1 for label, _ in rows if label == "ham")
    print(f"Saved {len(rows)} rows ({spam_count} spam, {ham_count} ham) to {OUTPUT_CSV}")
    return OUTPUT_CSV


if __name__ == "__main__":
    prepare_uci_dataset()
