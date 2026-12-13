# ScamRakshak — Frontend ↔ Backend API Integration Contract

Base URL is configured via `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Backend CORS (`backend/app/config.py`) must allow:

- `http://localhost:3000` / `http://127.0.0.1:3000` (local Vite dev & preview)
- `http://localhost:5173` / `http://127.0.0.1:5173` (optional Vite default)
- Deployed production Vercel origin (wildcards `*` are rejected)

---

## 1. Health Check

- **Endpoint:** `GET /api/v1/health`
- **Success Response (`200`):**

```json
{
  "success": true,
  "status": "healthy",
  "application_name": "ScamRakshak",
  "version": "1.0.0",
  "model_status": "loaded",
  "services": {
    "api": "available",
    "message_scanner": "available",
    "screenshot_ocr": "available",
    "url_scanner": "available"
  }
}
```

*(If Tesseract is unavailable on the host, `services.screenshot_ocr` returns `"unavailable_tesseract_missing"`.)*

---

## 2. Message Scanner

- **Endpoint:** `POST /api/v1/scan/message`
- **Content-Type:** `application/json`
- **Request Body (`MessageScanRequest`):**

```json
{
  "text": "Dear customer, your SBI account will be blocked today. Update KYC at sbi-kyc-update.in and share OTP.",
  "language": "auto",
  "source": "whatsapp"
}
```

- `text`: `5` to `5000` characters (trimmed)
- `language`: `"auto"` | `"en"` | `"hi"` | `"gu"`
- `source`: `"whatsapp"` | `"sms"` | `"email"` | `"other"` | `"screenshot"`

- **Response (`200`, `MessageScanResponse`):**
  - **Required by frontend validator:** `success: true`, plus valid `risk_score` (`0–100`) and/or `risk_level` (`"low"` | `"medium"` | `"high"`).
  - **Optional fields:** `scan_type`, `text`, `classification`, `category`, `summary`, `detected_indicators`, `highlighted_phrases`, `explanation` (`{ ai_explanation, rule_explanation, summary }`), `safety_recommendations`, `language`, `detected_language`, `model_status`, `limitations`.

---

## 3. Screenshot OCR Scanner

- **Endpoint:** `POST /api/v1/scan/image`
- **Content-Type:** `multipart/form-data`
- **Multipart Fields:**
  - `file` *(required)*: PNG, JPG, or WebP image (`max 10 MB`)
  - `language` *(optional, default `"auto"`)*: `"auto"` | `"en"` | `"hi"` | `"gu"`

- **Response (`200`, `ScreenshotScanResponse`):**
  - Same fields as `MessageScanResponse`, plus:
    - `extracted_text` / `ocr_text` (string)
    - `ocr_status`: `"completed"` | `"no_text_detected"` | `"failed"`
    - `ocr_languages_used`: string array (e.g. `["eng", "hin", "guj"]`)
  - When `ocr_status` is `"no_text_detected"`, `risk_score` and `risk_level` are `null`; the frontend allows manual text entry/review without fabricating a score.

---

## 4. URL Scanner

- **Endpoint:** `POST /api/v1/scan/url`
- **Content-Type:** `application/json`
- **Request Body (`UrlScanRequest`):**

```json
{
  "url": "http://sbi-kyc-update.in/verify"
}
```

- `url`: `3` to `2048` characters; blocks `javascript:`, `data:`, `vbscript:`, `file:`.

- **Response (`200`, `UrlScanResponse`):**
  - **Required by frontend validator:** `success: true`, `verification_status` (`"known_malicious"` | `"suspicious"` | `"no_known_threat"` | `"unable_to_verify"`).
  - **Optional fields:** `original_url`, `normalized_url`, `hostname`, `risk_score`, `risk_level`, `category`, `summary`, `url_indicators` (`[{ label, value }]`), `threat_intel` (`[{ provider, status }]`), `explanation`, `safety_recommendations`, `model_status`, `limitations`.

---

## 5. Error Response Structure

Non-2xx responses (`400`, `413`, `415`, `422`, `500`, `503`, `504`) and any payload with `success: false` follow `ErrorResponse`:

```json
{
  "success": false,
  "error": "Readable error explanation.",
  "detail": null
}
```

The frontend (`src/api/client.js`, `messageApi.js`, `urlApi.js`) explicitly rejects `success: false` and never renders failed responses as valid scan results.