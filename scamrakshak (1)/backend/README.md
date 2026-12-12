# ScamRakshak — Backend (Steps 1–4 Complete)

**Detect. Understand. Protect.**  
Built for **Rack It Up 2026 — AI for Everyday India**.

This folder contains the Python + FastAPI backend for **ScamRakshak**.  
- **Step 1 (Backend Foundation)**: Complete & verified.
- **Step 2 (Detection Intelligence Engine)**: Complete & verified.
- **Step 3 (Complete Scanners — Message, Screenshot OCR, URL)**: Complete & verified.
- **Step 4 (Frontend Integration, Final Testing & Deployment Prep)**: Complete & verified.

---

## What Is Built vs. What Is Planned

### Completed in Step 1 (Foundation)
- Modular FastAPI application (`app/main.py`, `app/config.py`)
- Environment-based settings with `python-dotenv` (`.env.example`)
- Explicit CORS configuration for the React frontend (`http://localhost:5173`)
- `GET /api/v1/health` health check endpoint returning real ML and OCR readiness
- Consistent JSON error responses compatible with `frontend/src/api/client.js`
- Reusable Pydantic schemas (`app/schemas/requests.py`, `app/schemas/responses.py`)
- Interactive Swagger API documentation at `/docs`

### Completed in Step 2 (Detection Intelligence Engine)
- **Unicode-Safe Preprocessing & Language Detection** (`app/detection/preprocessing.py`) for `en`, `hi`, `gu`, and `hinglish`
- **Context-Aware Multilingual Rule Engine** (`app/detection/rules.py`) with educational-context false-positive suppression
- **Lightweight ML Classifier** (`ml/` & `app/detection/ml_classifier.py`) — word + char TF-IDF + `LogisticRegression` trained on the **UCI SMS Spam Collection Dataset** (CC BY 4.0)
- **Deterministic Risk Scoring Engine** (`app/detection/risk_engine.py`) (`0–29` Low, `30–69` Medium, `70–100` High)
- **Multilingual Explainable Outputs** (`app/detection/explanations.py`) in English, Hindi, and Gujarati

### Completed in Step 3 (Complete Scanners)
1. **Message Scanner (`POST /api/v1/scan/message`)**
   - Analyzes SMS, WhatsApp messages, emails, and edited OCR text using the Step 2 hybrid engine.
2. **Screenshot OCR Scanner (`POST /api/v1/scan/image`)**
   - Accepts `multipart/form-data` with `file` (PNG/JPG/WebP, max 10 MB) and optional `language` (`auto`, `en`, `hi`, `gu`).
   - Validates actual binary image pixels with Pillow (`app/ocr/image_validator.py`) rather than trusting file extensions or MIME headers.
   - Extracts genuine text using Tesseract OCR (`app/ocr/tesseract_ocr.py`) with verified language-pack checks and guaranteed temporary-file cleanup.
   - Feeds extracted text through the shared Step 2 detection engine (`app/services/screenshot_analysis_service.py`).
   - Honestly returns `ocr_status: "no_text_detected"` without inventing a risk score when an image has no readable text, and returns HTTP `503` if Tesseract or a requested language pack is missing.
3. **URL Security Scanner (`POST /api/v1/scan/url`)**
   - Safely parses and inspects URLs offline via `urllib.parse` (`app/threat_intelligence/url_analyzer.py`) — detects HTTP-only links, raw IP hosts, internal/localhost/cloud-metadata addresses, URL shorteners, `@` spoofing, punycode (`xn--`), deep subdomains, and lookalike Indian bank/government domains.
   - Integrates **URLhaus** and optional **Google Safe Browsing v4** (`app/threat_intelligence/providers.py`) with bounded timeouts.
   - Returns the four honest states expected by the frontend: `known_malicious`, `suspicious`, `no_known_threat`, or `unable_to_verify`. Never treats an unavailable lookup as safe.

### Completed in Step 4 (Integration, Testing & Deployment Prep)
- Default CORS support for React Vite dev/preview origins (`localhost:3000`, `localhost:5173`, `localhost:4173`) plus custom production origins via `ALLOWED_ORIGINS` (wildcards rejected)
- End-to-end integration and security/contract test suite (`tests/test_step4_integration.py`)
- Production container & Render Blueprint setup (`backend/Dockerfile`, `backend/.dockerignore`, `render.yaml`) including `tesseract-ocr` + English (`eng`), Hindi (`hin`), and Gujarati (`guj`) language packs

---

## Security & Privacy Protections

- **Zero Destination Fetching**: The URL scanner **never** visits, fetches, downloads, executes, or resolves DNS for user-submitted URLs. Outbound requests go strictly to hardcoded threat-intelligence API endpoints, and external lookups are skipped for private/localhost/metadata hosts.
- **No Persistent Storage of User Inputs**: Submitted messages, URLs, and uploaded screenshots are never stored in a database or logged in full. Temporary re-encoded PNGs created for OCR are immediately unlinked in a `finally` block.
- **Content-Based Upload Validation**: Pillow verifies real image headers, pixel decoding, and a 25 MP decompression-bomb cap.

---

## Tesseract OCR Setup (Windows & Linux)

To enable live screenshot OCR locally on Windows:
1. Install **Tesseract OCR** (e.g., UB Mannheim Windows installer).
2. During installation, select **Additional language data**: **Hindi (`hin`)** and **Gujarati (`guj`)** alongside **English (`eng`)**.
3. If `tesseract.exe` is not on your `PATH`, set `TESSERACT_CMD` in `backend/.env`:
   ```env
   TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
   ```
4. Verify installed language packs:
   ```powershell
   tesseract --list-langs
   ```

---

## Threat Intelligence Configuration

In `backend/.env`:
```env
URLHAUS_ENABLED=true
URLHAUS_AUTH_KEY=
GOOGLE_SAFE_BROWSING_API_KEY=
THREAT_INTEL_TIMEOUT_SECONDS=6.0
```
- `URLHAUS_AUTH_KEY` and `GOOGLE_SAFE_BROWSING_API_KEY` are optional. If unavailable or unconfigured, static URL analysis still works and unverified clean-looking URLs honestly report `unable_to_verify`.

---

## API Examples

### 1. Message Scan (`POST /api/v1/scan/message`)
Request:
```json
{
  "text": "Dear customer, your SBI account will be blocked today. Update KYC immediately and share OTP.",
  "language": "auto",
  "source": "sms"
}
```

### 2. Screenshot OCR Scan (`POST /api/v1/scan/image`)
`multipart/form-data`:
- `file`: PNG/JPG/WebP image file (max 10 MB)
- `language`: `auto` | `en` | `hi` | `gu`

### 3. URL Scan (`POST /api/v1/scan/url`)
Request:
```json
{
  "url": "http://sbi-kyc-update.in/verify"
}
```

---

## ML Dataset Provenance & Real Evaluation Metrics

- **Dataset**: [UCI SMS Spam Collection Dataset](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) (Almeida & Hidalgo, 2012, DOI: `10.24432/C5CC84`, License: **CC BY 4.0**) — 5,574 real English SMS messages (`747` spam, `4,827` ham).
- **Model**: Word TF-IDF `(1, 2)` + Character `char_wb` TF-IDF `(3, 5)` + balanced `LogisticRegression` (stratified 80/20 split).
- **Measured Test-Split Metrics**: Accuracy `0.9928`, Precision `0.9862`, Recall `0.9597`, F1 `0.9728`, ROC-AUC `0.9954`.
- **Known Limitations**: ML classifier is English-only (skipped for Devanagari/Gujarati); OCR requires system Tesseract + `eng`/`hin`/`guj` traineddata packs; all risk scores are indicative assessments, not legal guarantees.

---

## Running Backend & Tests (Windows PowerShell)

```powershell
cd backend
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Running Backend & Tests (Linux / macOS)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Run all backend tests:
```bash
pytest -v
```

Run frontend tests (from repository root or `frontend/`):
```bash
npm test
```

---

## Frontend ↔ Backend Integration

1. Start the FastAPI backend on `http://localhost:8000`.
2. In `frontend/`, copy `frontend/.env.example` to `frontend/.env` and ensure:
   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```
3. Start the React frontend (`npm run dev` from root or `frontend/`).
4. Ensure `ALLOWED_ORIGINS` in `backend/.env` includes the frontend origin (`http://localhost:3000` or `http://localhost:5173` locally, or your deployed Vercel URL in production).

---

## Deploying Backend to Render (Recommended: Docker Runtime)

Render's native Python build image does not ship the `tesseract-ocr` binary or Hindi/Gujarati language data (`hin`, `guj`). Use the provided `backend/Dockerfile` and root `render.yaml` so Screenshot OCR works in all three languages in production:

1. Push the repository to GitHub (verify `.env` files are excluded by `.gitignore`).
2. In Render, click **New → Blueprint** (or **New → Web Service** using Docker with Root Directory `backend`).
3. Set environment variables in the Render dashboard:
   - `ENVIRONMENT=production`
   - `ALLOWED_ORIGINS=https://your-frontend.vercel.app` (your exact Vercel origin, no trailing slash, no `*`)
   - `URLHAUS_ENABLED=true`
   - `URLHAUS_AUTH_KEY=` *(optional)*
   - `GOOGLE_SAFE_BROWSING_API_KEY=` *(optional)*
   - `THREAT_INTEL_TIMEOUT_SECONDS=6.0`
4. Production start command (configured in `backend/Dockerfile`):
   ```sh
   uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
   ```
5. Health check path: `/api/v1/health`.
6. After Render deploys, copy your live service URL (e.g., `https://scamrakshak-api.onrender.com`), set `VITE_API_BASE_URL` in Vercel (without a trailing slash), and redeploy the frontend.

### Free-Tier Notes & Known Limitations
- **Render Free Tier Cold Starts**: Free web services spin down after inactivity; the first request after sleep can take ~30–60 seconds (note that the frontend uses a 6 s health-check timeout and 20–40 s scan timeouts, so click Retry if waking up from cold sleep).
- **Ephemeral Filesystem**: Free containers do not retain local disk writes across restarts. ScamRakshak intentionally never stores user messages, URLs, or screenshots on disk.
- **Native Python Fallback**: If deployed on a Python host without Docker/Tesseract installed, Message and URL scanners still run normally while `/api/v1/health` reports `screenshot_ocr: "unavailable_tesseract_missing"` and `/api/v1/scan/image` returns HTTP `503`.
- **Threat Intelligence Rate Limits**: URLhaus (optional Auth-Key) and Google Safe Browsing (optional API key) are subject to external network timeouts and free-tier quotas; unverified clean-looking URLs return `unable_to_verify`.

