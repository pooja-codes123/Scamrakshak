# ScamRakshak — Frontend

**Detect. Understand. Protect.**  
Built for **Rack It Up 2026 — AI  for Everyday India**.

## Tech Stack

- React + Vite (JavaScript)
- Tailwind CSS v4
- React Router (`react-router-dom`)
- Lucide Icons (`lucide-react`)

## Local Development (Windows PowerShell)

Navigate to the frontend directory and install dependencies:

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173/](http://localhost:5173/) in your browser.

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
VITE_API_BASE_URL=http://localhost:8000
```

In production (e.g., Vercel), set `VITE_API_BASE_URL` to your deployed FastAPI backend URL (without a trailing slash).

## Backend Integration Contract (FastAPI)

The frontend expects these endpoints on `VITE_API_BASE_URL`:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Backend health check |
| POST | `/api/v1/scan/message` | Scan text messages |
| POST | `/api/v1/scan/image` | Scan screenshots using OCR |
| POST | `/api/v1/scan/url` | Analyze suspicious URLs |

### Request Formats

**Message scanning:**

```json
{
  "text": "...",
  "language": "auto|en|hi|gu",
  "source": "whatsapp|sms|email|other"
}
```

**Image scanning:**  
Multipart/form-data containing `file` and optional `language`.

**URL scanning:**

```json
{
  "url": "https://..."
}
```

**Important for Backend Developer:** Enable CORS in FastAPI (`CORSMiddleware`) for:

- `http://localhost:5173` (local development)
- Your deployed Vercel frontend URL.

## Production Build

```powershell
npm run build
npm run preview
```

---

# Step 10.3: Run Lint & Final Production Build Check

In VS Code's terminal, run the following commands one by one.

### 1. Check Code Quality with ESLint

```powershell
npm run lint
```

This checks JavaScript and JSX files for unused variables, syntax issues, and React Hook mistakes.

### 2. Run the Production Build

Run the production build again after adding `public/_redirects`:

```powershell
npm run build
```

### 3. Preview the Production Build Locally

```powershell
npm run preview
```

Open the URL printed in the terminal (usually `http://localhost:4173/`).

Test the following routes:

- `/`
- `/dashboard`
- `/scan/message`
- `/scan/screenshot`
- `/scan/url`
- `/learn`
- `/help`

Press `Ctrl + C` in the terminal when finished.

---

# Complete ScamRakshak Frontend Reference (Deliverables A–H)

## A. Complete Project Structure

The frontend follows a modular React + Vite architecture with separate components, pages, API integration utilities, and styling.

## B. Implemented Pages

### 1. Landing Page (`/`)

- 10 sections with an interactive "Replay the scan" sample WhatsApp/SMS preview.
- Three scanner showcases.
- Hybrid detection explanation.
- Seven common Indian scams index.
- English, Hindi, and Gujarati language support.
- Privacy rules and emergency 1930 CTA.

### 2. Dashboard (`/dashboard`)

- Time-of-day greeting.
- Quick message box that passes prefilled text into `/scan/message`.
- Screenshot and link scanning shortcuts.
- Honest empty scan history.
- Awareness highlights.

### 3. Message Scanner (`/scan/message`)

- Large text area.
- Paste and Clear actions.
- Character counter.
- Language and source selectors.
- Sample text inserters.
- Loading animation.
- Offline error handling.
- Complete scan result view.

### 4. Screenshot Scanner (`/scan/screenshot`)

- Drag-and-drop and file browsing.
- PNG, JPG, and WebP support (up to 10 MB).
- Image preview with memory cleanup.
- Remove and Replace functionality.
- Backend OCR text display.
- Editable OCR text with re-analysis functionality.

### 5. URL Scanner (`/scan/url`)

- Warning against opening suspicious links.
- URL validation.
- Four-state verdict legend.
- Safe plain-text URL display.
- URL analysis result view.

### 6. Scan Result Views

Integrated into all three scanners through `ScanResultView.jsx` and `UrlResultView.jsx`.

Features include:

- High, Medium, and Low risk bands.
- Segmented risk score rail.
- Safety disclaimer.
- Interactive annotated text.
- Detected indicators.
- Actionable safety recommendations.

### 7. Scam Awareness Centre (`/learn`)

- Seven common Indian scams.
- Editorial-style awareness index.

### 8. Individual Scam Detail Pages (`/learn/:slug`)

- Annotated scam examples.
- Warning signs.
- Prevention guidance.
- Sticky 1930 emergency action box.
- Previous/Next navigation.

### 9. Emergency Help Centre (`/help`)

- Multilingual 1930 emergency section.
- cybercrime.gov.in integration.
- Larger text toggle.
- Ordered emergency response steps.
- Interactive four-item evidence checklist.

## C. Design Preservation & Necessary Corrections

### Preserved Design System

- Warm Paper: `#F7F8F4`
- Deep Forest: `#103B35`
- Muted Teal: `#287C70`
- Electric Lime: `#D7F36A` (used only on Forest surfaces or dark-ink fills).
- Danger Coral: `#E45B52`
- Warning Amber: `#E9A23B`
- Typography: Space Grotesk, Manrope, Noto Sans Devanagari, and Noto Sans Gujarati.
- Script line-height: 1.85.
- Asymmetrical editorial layouts.
- Signature annotated document experience.

### Necessary Improvements Over the HTML Prototype

- Replaced simulated `setTimeout` timers, fixed 87 scores, and fake OCR text with real FastAPI API calls and honest offline error handling.
- Replaced hardcoded dashboard "Recent scans" with an honest empty state instead of inventing user scan activity.
- Corrected safety wording:
  - Preserve suspicious messages and screenshots as evidence instead of deleting them.
  - Never disclose OTPs to anyone, including callers claiming to be bank staff.
  - Verify unsolicited KYC links through official bank apps or websites.

## D. Functionality Status

### Works Without Backend

- All navigation.
- Interactive Landing Page preview.
- Dashboard quick-paste routing.
- Client-side validation across all three scanners.
- Screenshot drag-and-drop preview and removal.
- Scam Awareness Centre and all seven detail pages.
- Emergency Help Centre (EN/HI/GU).
- Larger text functionality.
- Interactive evidence checklist.
- Responsive desktop and mobile layouts.

### Requires Backend Integration

The following features require your teammate's FastAPI backend:

- Live message scam scoring and highlighting.
- Genuine screenshot OCR extraction.
- Live URL threat-intelligence lookup.

## E. Connecting Your Teammate's Backend

Your teammate should run FastAPI locally on port `8000` or deploy it to Render.

Enable CORS for:

- `http://localhost:5173`
- Your deployed frontend domain.

### Expected API Response Fields

The frontend handles the following response fields automatically through `src/api/messageApi.js` and `src/api/urlApi.js`.

**Message/Image Response:**

- `risk_score`
- `risk_level`
- `category`
- `classification`
- `summary`
- `detected_indicators`
- `highlighted_phrases`
- `explanation`
- `ai_explanation`
- `rule_explanation`
- `safety_recommendations`
- `language`
- `model_status`
- `limitations`
- `extracted_text`
- `ocr_status` (for images)

**URL Response:**

- `normalized_url`
- `verification_status`
  - `known_malicious`
  - `suspicious`
  - `no_known_threat`
  - `unable_to_verify`
- `summary`
- `url_indicators`
- `threat_intel`
- `explanation`
- `safety_recommendations`
- `limitations`

Once your teammate provides the deployed backend URL, update `VITE_API_BASE_URL` in your hosting dashboard and redeploy.

## F. Testing Summary

### Executed & Verified

- `npm run build` passed successfully.
- Build completed in approximately 439 ms.
- Generated `dist/index.html`.
- Generated CSS and JavaScript assets.
- All pages and scanners were verified opening cleanly in the browser.

### Pending Verification (Step 10.3)

- Run `npm run lint`.
- Run `npm run build` again.
- Run `npm run preview`.
- Test all application routes in the production preview.

## G. Quick Beginner Cheat Sheet (Windows PowerShell)

**Start the application:**

```powershell
cd C:\Users\jayes\ScamRakshak\frontend
npm run dev
```

**Stop the application:**

Click the terminal and press `Ctrl + C` (then `Y` + Enter if prompted).

**Restart the application:**

Stop the application using `Ctrl + C`, then run:

```powershell
npm run dev
```

### Common Issues

**Port 5173 is already in use:**

Vite will automatically select another available port, such as `5174`, or close the older terminal session.

**Changes in `.env` are not applied:**

Stop the development server using `Ctrl + C` and restart `npm run dev`. Vite reads environment variables when the server starts.

## H. Deploying the Frontend (Vercel Free Tier)

### Step 1: Push Your Project to GitHub

Push your complete ScamRakshak project to a GitHub repository.

### Step 2: Import the Repository into Vercel

1. Visit [https://vercel.com/](https://vercel.com/).
2. Sign in using GitHub.
3. Click **Add New → Project**.
4. Import your ScamRakshak repository.

### Step 3: Configure Project Settings

Set the following:

| Setting | Value |
|---|---|
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist` |

### Step 4: Configure Environment Variables

Under Environment Variables, add:

**Name:**

```text
VITE_API_BASE_URL
```

**Value:**

```text
https://scamrakshak-api.onrender.com
```

Replace the example URL with your teammate's actual deployed FastAPI backend URL.

### Step 5: Deploy

Click **Deploy**.

Your `vercel.json` configuration automatically handles React Router page refreshes, provided it contains the correct rewrite rules.

---

**ScamRakshak — Detect. Understand. Protect.**

Built for **Rack It Up 2026 — AI for Everyday India**.
