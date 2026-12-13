# ScamRakshak — Frontend

**Detect. Understand. Protect.**

Built for **Rack It Up 2026 — AI for Everyday India**.

The ScamRakshak frontend is a multilingual digital safety interface that helps users analyze suspicious messages, screenshots, and website links.

---

## Technology Stack

- React 19
- JavaScript
- Vite
- Tailwind CSS v4
- React Router
- Lucide React
- Vitest
- React Testing Library
- oxlint

## Visual Design System

### Colour Palette

| Colour | Hex |
|---|---|
| Deep Forest | `#103B35` |
| Muted Teal | `#287C70` |
| Warm Paper | `#F7F8F4` |
| Electric Lime | `#D7F36A` |
| Danger Coral | `#E45B52` |
| Warning Amber | `#E9A23B` |
| Primary Text | `#172A27` |

### Typography

- **Bricolage Grotesque:** Headings and display text.
- **Instrument Sans:** Body text, forms, and interface elements.
- **Noto Sans Devanagari:** Hindi.
- **Noto Sans Gujarati:** Gujarati.

---

## Frontend Features

### Main Application Pages

- Landing Page
- Scanner Dashboard
- Message Scanner
- Screenshot Scanner
- URL Scanner
- Awareness Centre
- Scam Detail Pages
- Emergency Help Centre

### Navigation

The application uses React Router for navigation.

The dashboard provides direct access to all three scanners:

- Message Scanner
- Screenshot Scanner
- URL Scanner

The navbar also provides access to the Home, Scan, Awareness, and Emergency sections.

### Multilingual Interface

Supported interface languages:

- English
- Hindi
- Gujarati

Translations are maintained in:

```text
src/data/translations.js
```

Language state and context are managed through:

```text
src/context/
src/hooks/
```

---

## Project Structure

```text
frontend/
│
├── public/
│   ├── favicon.svg
│   ├── icons.svg
│   └── _redirects
│
├── src/
│   ├── api/
│   │   ├── client.js
│   │   ├── healthApi.js
│   │   ├── imageApi.js
│   │   ├── messageApi.js
│   │   └── urlApi.js
│   │
│   ├── assets/
│   │
│   ├── components/
│   │
│   ├── context/
│   │
│   ├── data/
│   │   ├── scamsData.js
│   │   └── translations.js
│   │
│   ├── hooks/
│   │
│   ├── layouts/
│   │
│   ├── pages/
│   │
│   ├── test/
│   │
│   ├── utils/
│   │
│   ├── App.jsx
│   ├── App.css
│   ├── index.css
│   └── main.jsx
│
├── .env.example
├── API_CONTRACT.md
├── index.html
├── package.json
├── vercel.json
├── vite.config.js
├── vitest.config.js
└── README.md
```

---

## Prerequisites

- Node.js 24.x
- npm
- A running ScamRakshak FastAPI backend

## Local Development

### 1. Navigate to the frontend

```powershell
cd frontend
```

### 2. Configure environment variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Configure:

```env
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Install dependencies

```powershell
npm install
```

### 4. Start the development server

```powershell
npm run dev
```

Open:

http://localhost:3000

---

## Available Scripts

| Command | Purpose |
|---|---|
| `npm run dev` | Start Vite development server |
| `npm run lint` | Run oxlint |
| `npm test` | Run Vitest test suite |
| `npm run build` | Generate production build |
| `npm run preview` | Preview production build |

### Run Linting

```powershell
npm run lint
```

### Run Tests

```powershell
npm test
```

### Build for Production

```powershell
npm run build
```

The production bundle is generated in:

```text
frontend/dist/
```

---

## Backend Integration

The frontend communicates with the FastAPI backend through the API client modules.

| Feature | Endpoint |
|---|---|
| Health Check | `GET /api/v1/health` |
| Message Scanner | `POST /api/v1/scan/message` |
| Screenshot Scanner | `POST /api/v1/scan/image` |
| URL Scanner | `POST /api/v1/scan/url` |

The API integration contract is documented in:

```text
API_CONTRACT.md
```

Configure `VITE_API_BASE_URL` to point to the backend.

For local development:

```env
VITE_API_BASE_URL=http://localhost:8000
```

For production, use the deployed Render backend URL.

---

## Frontend Testing

The test suite uses:

- Vitest
- React Testing Library
- User interaction testing
- API integration tests
- Accessibility-related tests
- Multilingual translation tests

Run the complete suite:

```powershell
npm test
```

Run linting:

```powershell
npm run lint
```

---

## Deployment — Vercel

The frontend is configured for Vercel deployment.

Configuration file:

```text
vercel.json
```

The SPA rewrite configuration supports direct application routes and page refreshes.

Set this environment variable in Vercel:

```env
VITE_API_BASE_URL=https://YOUR-BACKEND-URL
```

Replace the placeholder with the actual deployed backend URL.

Redeploy after changing production environment variables.

---

## Important Capability Notes

- The frontend supports English, Hindi, and Gujarati interface translations.
- The backend uses an English-trained ML classifier and multilingual deterministic rules.
- Hindi and Gujarati do not use the English-trained ML model.
- Hinglish detection uses the implemented rules; do not describe it as independently trained multilingual ML.
- Risk scores are indicative assessments, not guaranteed probabilities.
- A URL marked `no_known_threat` is not guaranteed safe.

---

## Related Documentation

- [Root Project README](../README.md)
- [Frontend ↔ Backend API Contract](./API_CONTRACT.md)
- [Backend Documentation](../backend/README.md)

---

**ScamRakshak — Detect. Understand. Protect.**