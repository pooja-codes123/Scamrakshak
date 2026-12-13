# ScamRakshak — Backend

**Detect. Understand. Protect.**

Built for **Rack It Up 2026 — AI for Everyday India**.

The ScamRakshak backend provides the APIs and detection services responsible for message analysis, screenshot OCR, URL inspection, risk assessment, and safety explanations.

---

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| API Framework | FastAPI |
| Data Validation | Pydantic |
| ML Framework | scikit-learn |
| Model | TF-IDF + Logistic Regression |
| Image Processing | Pillow |
| OCR | Tesseract |
| URL Intelligence | URLhaus, optional Google Safe Browsing |
| Testing | pytest |
| Deployment | Docker + Render |

---

## Backend Architecture

```text
backend/
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── health.py
│   │       └── scan.py
│   │
│   ├── detection/
│   │   ├── explanations.py
│   │   ├── ml_classifier.py
│   │   ├── preprocessing.py
│   │   ├── risk_engine.py
│   │   └── rules.py
│   │
│   ├── ocr/
│   │   ├── image_validator.py
│   │   └── tesseract_ocr.py
│   │
│   ├── schemas/
│   │   ├── requests.py
│   │   └── responses.py
│   │
│   ├── services/
│   │   ├── message_analysis_service.py
│   │   ├── screenshot_analysis_service.py
│   │   └── url_analysis_service.py
│   │
│   ├── threat_intelligence/
│   │   ├── providers.py
│   │   └── url_analyzer.py
│   │
│   ├── config.py
│   ├── main.py
│   └── security.py
│
├── bin/
│   └── Tesseract binary and license information
│
├── ml/
│   ├── data/
│   ├── models/
│   │   ├── scam_text_classifier.joblib
│   │   └── model_metadata.json
│   └── training/
│       ├── prepare_dataset.py
│       └── train_model.py
│
├── tessdata/
│   ├── eng.traineddata
│   ├── hin.traineddata
│   └── guj.traineddata
│
├── tests/
├── .dockerignore
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Core API Endpoints

All API endpoints use the `/api/v1` prefix.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Backend and service health |
| POST | `/api/v1/scan/message` | Analyze message text |
| POST | `/api/v1/scan/image` | Extract and analyze screenshot text |
| POST | `/api/v1/scan/url` | Inspect suspicious website URL |

Interactive API documentation:

```text
http://localhost:8000/docs
```

---

## 1. Message Analysis

**Endpoint**

```text
POST /api/v1/scan/message
```

### Request

```json
{
  "text": "Your bank account will be blocked. Update KYC immediately and share your OTP.",
  "language": "auto",
  "source": "whatsapp"
}
```

### Supported inputs

- SMS
- WhatsApp messages
- Email text
- Manually edited OCR text

### Detection pipeline

1. Input validation.
2. Text preprocessing.
3. Language identification.
4. Deterministic fraud-rule evaluation.
5. English ML classification when supported.
6. Risk assessment.
7. Explanation generation.
8. Safety recommendations.

---

## 2. Screenshot Analysis

**Endpoint**

```text
POST /api/v1/scan/image
```

### Accepted formats

- PNG
- JPG/JPEG
- WebP

### Upload limits

- Maximum file size: 10 MB.
- Maximum image size: 25 megapixels.

### OCR capabilities

Tesseract OCR supports:

| Language | Tesseract language code |
|---|---|
| English | `eng` |
| Hindi | `hin` |
| Gujarati | `guj` |

### Image processing

Pillow is used for:

- Image validation.
- Actual file-content verification.
- EXIF orientation handling.
- Transparent-image compositing.
- Image preprocessing.
- Temporary PNG generation.

Temporary OCR files are cleaned up after processing.

### User workflow

1. Upload a screenshot.
2. Backend validates the image.
3. OCR extracts text.
4. Extracted text and the initial analysis are displayed.
5. User can edit extracted text.
6. Edited text can be analyzed again.

If no readable text is detected, the backend does not fabricate a risk score.

**Implementation note:** The current implementation uses Pillow and Tesseract rather than OpenCV. The initial screenshot request performs OCR and analysis together, followed by editable OCR review and re-analysis.

---

## 3. URL Analysis

**Endpoint**

```text
POST /api/v1/scan/url
```

### Request

```json
{
  "url": "http://example-suspicious-domain.in/verify"
}
```

### Analysis capabilities

- URL parsing and normalization.
- Suspicious hostname detection.
- IP-based URL checks.
- Punycode and IDN indicators.
- Brand impersonation patterns.
- Suspicious subdomains.
- URL shortener checks.
- Sensitive query parameter sanitization.
- Private and reserved IP protection.

### Threat intelligence

Supported providers:

- URLhaus.
- Optional Google Safe Browsing.

Provider availability depends on configuration and external service availability.

### URL verification outcomes

| Status | Meaning |
|---|---|
| `known_malicious` | Threat intelligence identified a known malicious URL. |
| `suspicious` | Static analysis identified suspicious characteristics. |
| `no_known_threat` | Available checks did not identify a known threat. |
| `unable_to_verify` | The URL could not be reliably verified. |

**Security principle:** Submitted URLs are inspected statically. The backend does not automatically open or fetch the submitted destination.

A `no_known_threat` result does not guarantee that a website is safe.

---

## AI and Detection Engine

ScamRakshak combines machine learning and deterministic detection rules.

### Machine Learning Classifier

The ML pipeline uses:

- Word-level TF-IDF.
- Character-level TF-IDF.
- Logistic Regression.
- The UCI SMS Spam Collection dataset.

The trained artifact is stored at:

```text
ml/models/scam_text_classifier.joblib
```

Model metadata is stored at:

```text
ml/models/model_metadata.json
```

### Language Scope

The classifier is trained on English SMS data.

| Language | Detection approach |
|---|---|
| English | ML + deterministic rules |
| Hindi | Deterministic rules |
| Gujarati | Deterministic rules |
| Hinglish | Deterministic rules |

The English-trained classifier is not represented as a multilingual ML model.

### Rule-Based Detection

The detection engine includes indicators associated with:

- OTP and PIN theft.
- UPI payment traps.
- Fake KYC requests.
- Banking and government impersonation.
- Digital arrest threats.
- Fake job offers.
- Investment and loan scams.
- Suspicious links.
- Urgency and pressure tactics.

### Risk Assessment

The risk engine produces an indicative score from 0 to 100.

| Score | Classification |
|---|---|
| 0–29 | Low |
| 30–69 | Medium |
| 70–100 | High |

The engine combines available detection signals and generates explanations and safety recommendations.

The score is not a calibrated probability of fraud.

---

## Installation and Local Development

### Prerequisites

- Python 3.12.
- pip.
- Tesseract OCR for local screenshot processing.
- Windows, Linux, or macOS.

### 1. Navigate to the backend

From the project root:

```powershell
cd backend
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

### 5. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The saved ML artifact is version-sensitive. Use the scikit-learn version pinned in `requirements.txt` and recorded in `ml/models/model_metadata.json`.

### 6. Start the API server

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

http://localhost:8000

Health endpoint:

http://localhost:8000/api/v1/health

Interactive API documentation:

http://localhost:8000/docs

---

## Environment Variables

Configuration is provided through:

```text
.env.example
```

Important settings include:

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application name |
| `APP_VERSION` | API version |
| `ENVIRONMENT` | Runtime environment |
| `ALLOWED_ORIGINS` | Trusted frontend origins |
| `TESSERACT_CMD` | Optional custom Tesseract executable path |
| `URLHAUS_ENABLED` | Enable or disable URLhaus |
| `URLHAUS_AUTH_KEY` | Optional URLhaus authentication |
| `GOOGLE_SAFE_BROWSING_API_KEY` | Optional Google Safe Browsing key |
| `THREAT_INTEL_TIMEOUT_SECONDS` | Threat-intelligence request timeout |
| `TRUST_PROXY_HEADERS` | Enable trusted reverse-proxy header handling |
| `TRUSTED_PROXY_IPS` | Trusted proxy addresses |

Use the actual variable names supported by `app/config.py` and `.env.example` when configuring your deployment.

Never commit real API keys or credentials.

---

## Running Tests

Activate the backend virtual environment first.

Run the full test suite:

```powershell
pytest -v
```

Run a specific test file:

```powershell
pytest -v tests/test_detection_engine.py
```

The test suite covers:

- Detection engine.
- ML artifact loading.
- Risk assessment.
- Health endpoint.
- Message scanning.
- Screenshot OCR.
- URL analysis.
- URL privacy and SSRF protection.
- Security hardening.
- Integration behaviour.

---

## Security and Privacy

The backend includes:

- Pydantic request validation.
- Message and image input limits.
- Image-content verification.
- Temporary-file cleanup.
- Privacy-conscious application logging.
- Error-response sanitization.
- CORS origin validation.
- Security response headers.
- Proxy-aware rate limiting.
- Static URL inspection.
- SSRF protections.
- Sensitive URL query sanitization.
- No default storage of submitted messages, images, or URLs.

The in-memory rate limiter is single-process and resets when the backend restarts.

---

## Docker Deployment

The backend includes:

```text
Dockerfile
.dockerignore
```

The Docker image:

- Uses Python 3.12 slim.
- Installs FastAPI dependencies.
- Installs Tesseract OCR.
- Includes English, Hindi, and Gujarati OCR language packs.
- Preserves the trained ML model.
- Runs the application as a non-root user.
- Binds to the deployment-provided port.

Build locally from the backend directory:

```powershell
docker build -t scamrakshak-backend .
```

Run locally:

```powershell
docker run -p 8000:8000 scamrakshak-backend
```

---

## Deployment — Render

The backend is configured for Render through:

```text
render.yaml
```

The deployment uses the backend Dockerfile.

Important production configuration:

- Set `ALLOWED_ORIGINS` to the deployed Vercel frontend origin.
- Configure optional threat-intelligence credentials securely.
- Preserve the ML model artifact.
- Ensure Tesseract and its language packs are available.
- Keep trusted proxy settings consistent with the deployment environment.

Health check:

```text
/api/v1/health
```

---

## Known Limitations

1. The ML classifier is English-trained and does not provide equivalent Hindi, Gujarati, or Hinglish ML coverage.
2. The Indian scam benchmark is small and intended for demonstration and regression testing.
3. OCR accuracy depends on image quality and language selection.
4. URL threat intelligence depends on external provider availability and configured credentials.
5. Newly created malicious URLs may not yet appear in threat-intelligence feeds.
6. The in-memory rate limiter is not distributed across multiple backend instances.
7. Risk scores are indicative triage assessments, not guaranteed fraud probabilities.

---

## Responsible Use

ScamRakshak helps users recognize suspicious digital activity but cannot guarantee that every scam will be detected.

Users should verify banking, payment, and government requests through official channels.

For suspected cyber financial fraud in India:

- Call **1930**.
- Report at https://cybercrime.gov.in/.

---

**ScamRakshak — Detect. Understand. Protect.**