# ScamRakshak — Detect. Understand. Protect.

An AI-assisted, multilingual digital safety platform that helps people in India recognize suspicious messages, screenshots, and website links before sharing money, OTPs, or personal information.

Built for **Rack It Up 2026 — AI for Everyday India**.

---

## Overview

ScamRakshak provides three ways to investigate potentially fraudulent digital content:

- **Message Scanner:** Analyze suspicious SMS, WhatsApp messages, and emails.
- **Screenshot Scanner:** Extract text from screenshots using OCR and analyze the extracted content.
- **URL Scanner:** Inspect suspicious website links using static URL analysis and configured threat-intelligence providers.

The platform combines machine learning, deterministic fraud-detection rules, explainable risk assessment, and practical safety guidance.

## Key Features

### 1. Message Scanner
- Supports SMS, WhatsApp, and email text.
- Automatic language detection.
- English, Hindi, Gujarati, and Hinglish rule-based detection.
- English-trained TF-IDF + Logistic Regression classifier.
- Suspicious phrase identification.
- Risk explanations and recommended safety actions.

### 2. Screenshot Scanner
- PNG, JPG/JPEG, and WebP image support.
- Tesseract OCR with English, Hindi, and Gujarati language data.
- Pillow-based image validation and preprocessing.
- 10 MB upload limit and 25-megapixel image limit.
- Editable extracted text and re-analysis.
- Honest handling of screenshots with no readable text.

### 3. URL Scanner
- Static URL inspection without opening submitted websites.
- Suspicious domain and URL-pattern detection.
- IP address, hostname, punycode, and impersonation checks.
- URLhaus threat-intelligence integration.
- Optional Google Safe Browsing integration.
- Privacy-conscious URL sanitization.
- Distinguishes known malicious, suspicious, no-known-threat, and unable-to-verify results.

### 4. Awareness Centre
Educational guides covering seven scam categories:
- UPI and payment scams
- Banking and KYC scams
- OTP theft
- Fake job scams
- Investment scams
- Digital arrest scams
- Phishing websites

### 5. Emergency Help Centre
- Indian cybercrime helpline: **1930**
- Official reporting portal: https://cybercrime.gov.in/
- Practical steps for responding to suspected fraud.
- Evidence-preservation checklist.
- English, Hindi, and Gujarati interface support.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, JavaScript, Vite |
| Styling | Tailwind CSS v4 |
| Navigation | React Router |
| Icons | Lucide React |
| Frontend Testing | Vitest, React Testing Library |
| Linting | oxlint |
| Backend | Python, FastAPI, Pydantic |
| Machine Learning | scikit-learn, TF-IDF, Logistic Regression |
| Image Processing | Pillow |
| OCR | Tesseract |
| Threat Intelligence | URLhaus, optional Google Safe Browsing |
| Backend Testing | pytest |
| Frontend Hosting | Vercel |
| Backend Hosting | Render with Docker |

## Architecture

```text
ScamRakshak/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── context/
│   │   ├── data/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── test/
│   │   └── utils/
│   ├── .env.example
│   ├── package.json
│   ├── vite.config.js
│   ├── vitest.config.js
│   └── README.md
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── detection/
│   │   ├── ocr/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── threat_intelligence/
│   │   ├── config.py
│   │   ├── main.py
│   │   └── security.py
│   ├── bin/
│   ├── ml/
│   │   ├── data/
│   │   ├── models/
│   │   └── training/
│   ├── tessdata/
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   ├── requirements.txt
│   └── README.md
│
├── .gitignore
├── package.json
├── package-lock.json
├── render.yaml
└── README.md
```

---

## AI and Detection Architecture

ScamRakshak uses a hybrid detection approach.

### Machine Learning
The English-trained classifier uses:
- Word-level TF-IDF features.
- Character-level TF-IDF features.
- Logistic Regression.

The model is trained using the UCI SMS Spam Collection dataset.

**Language limitation:** The ML classifier is English-trained. Hindi, Gujarati, and Hinglish rely on deterministic multilingual detection rules rather than equivalent multilingual ML models.

### Rule-Based Detection
The rule engine identifies indicators associated with:
- OTP and PIN theft.
- UPI payment traps.
- Fake KYC and account-blocking messages.
- Digital arrest threats.
- Fake jobs and investment schemes.
- Impersonation.
- Urgency and suspicious links.

### Risk Assessment

Results include an indicative risk score from 0 to 100:

| Score | Risk level |
|---|---|
| 0–29 | Low |
| 30–69 | Medium |
| 70–100 | High |

The score is a triage indicator, not a calibrated probability or guarantee that content is fraudulent or safe.

---

## Privacy and Security

ScamRakshak follows privacy-conscious processing principles:

- Submitted messages, screenshots, and URLs are not stored by default.
- Uploaded images are validated before OCR.
- Temporary OCR files are cleaned up.
- Suspicious URLs are inspected statically rather than automatically opened.
- Sensitive URL values are sanitized before external threat-intelligence lookups.
- API errors and logs are designed to avoid exposing submitted content.
- The application does not ask users for OTPs, UPI PINs, or banking passwords.

## Local Development

### Prerequisites

- Python 3.12
- Node.js 24.x
- npm
- Git
- Tesseract OCR for local screenshot scanning

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ScamRakshak
```

Replace the placeholder with your actual repository URL.

### 2. Configure and start the backend

Open PowerShell in the project root:

```powershell
cd backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

Copy-Item .env.example .env

python -m pip install --upgrade pip
pip install -r requirements.txt

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:
http://localhost:8000

API health check:
http://localhost:8000/api/v1/health

Interactive API documentation:
http://localhost:8000/docs

### 3. Configure and start the frontend

Open a second PowerShell terminal in the project root:

```powershell
cd frontend

Copy-Item .env.example .env

npm install
npm run dev
```

Frontend:
http://localhost:3000

The frontend uses `VITE_API_BASE_URL` to communicate with the backend.

---

## Testing and Verification

### Frontend

Run these commands from the frontend directory:

```powershell
npm run lint
npm test
npm run build
```

### Backend

Activate the backend virtual environment and run:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1

pytest -v
```

---

## Environment Configuration

### Frontend

File: `frontend/.env.example`

```env
VITE_API_BASE_URL=http://localhost:8000
```

For production, set this variable to the deployed backend URL in Vercel.

### Backend

File: `backend/.env.example`

Configure allowed frontend origins, OCR settings, and optional threat-intelligence credentials.

Never commit real `.env` files or API keys.

---

## Deployment

### Frontend — Vercel

Deploy the `frontend/` application to Vercel.

Configure:

```env
VITE_API_BASE_URL=https://YOUR-BACKEND-URL
```

The Vercel configuration handles SPA routing.

### Backend — Render

Deploy the backend using:
- `render.yaml`
- `backend/Dockerfile`
- `backend/.dockerignore`

The Docker image installs Tesseract and the English, Hindi, and Gujarati OCR language packs.

Set the production `ALLOWED_ORIGINS` to the actual deployed frontend origin.

The backend health endpoint is:

```text
/api/v1/health
```

Live service availability depends on the hosting environment and configuration.

---

## Known Limitations

1. The ML classifier is trained on English SMS data; Hindi, Gujarati, and Hinglish use rule-based detection.
2. The Indian scam evaluation benchmark is small and intended for demonstration, not broad real-world accuracy claims.
3. OCR accuracy depends on screenshot quality, text clarity, and language selection.
4. Threat-intelligence coverage depends on provider availability and configured credentials.
5. A URL classified as `no_known_threat` is not guaranteed safe.
6. The in-memory rate limiter is single-process and resets when the service restarts.
7. The screenshot workflow provides editable OCR review after the initial OCR analysis.

---

## Responsible Use

ScamRakshak is a digital safety assistance tool, not a replacement for official verification or professional investigation.

A low-risk result does not guarantee that a message or website is safe. Users should independently verify suspicious requests through official channels.

For suspected cyber financial fraud in India, contact **1930** and report through https://cybercrime.gov.in/.

---

**ScamRakshak — Detect. Understand. Protect.**