# MediSense-AI 🏥
**AI-Powered Multi-Modal Healthcare Assistant**
*An Artificial Intelligence & Data Science Mini-Project*

---

## ⚠️ Medical Disclaimer
This application provides **preliminary, informational health guidance only**.
It is NOT a substitute for professional medical diagnosis, advice, or treatment.
Always consult a qualified healthcare provider for any health concern.

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite + TypeScript + Tailwind CSS |
| Animation | Framer Motion |
| Charts | Recharts |
| Icons | Lucide React |
| PWA | vite-plugin-pwa (Workbox) |
| Backend | Python 3.12 + FastAPI + Uvicorn |
| Database | MongoDB (Motor async driver) |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| AI/ML | Scikit-learn, Transformers, OpenCV, pytesseract, SHAP |

---

## 📁 Project Structure

```
medi_sence/
├── backend/
│   ├── app/
│   │   ├── main.py              ← FastAPI app entry point
│   │   ├── config.py            ← Settings from .env
│   │   ├── database/
│   │   │   └── connection.py    ← Async MongoDB via Motor
│   │   ├── schemas/
│   │   │   └── __init__.py      ← All Pydantic models & enums
│   │   ├── utils/
│   │   │   ├── auth.py          ← JWT + bcrypt
│   │   │   └── helpers.py       ← Utility functions
│   │   ├── ai/
│   │   │   ├── text_processor.py         ← NLP symptom analysis
│   │   │   ├── image_processor.py        ← CNN + OCR image analysis
│   │   │   ├── vital_processor.py        ← Vital signs encoder
│   │   │   ├── fusion_engine.py          ← Multimodal late-fusion
│   │   │   ├── urgency_classifier.py     ← LOW/MEDIUM/HIGH + red flags
│   │   │   ├── reasoning_engine.py       ← Assessment generation
│   │   │   ├── recommendation_engine.py  ← Personalized advice
│   │   │   └── explainability.py         ← SHAP/LIME explanations
│   │   └── routes/
│   │       ├── auth.py          ← /api/auth/*
│   │       ├── assessment.py    ← /api/assessment/*
│   │       ├── vitals.py        ← /api/vitals
│   │       ├── history.py       ← /api/history/*
│   │       └── chat.py          ← /api/chat
│   ├── requirements.txt
│   └── .env                     ← Create this (see setup below)
│
└── frontend/
    ├── src/
    │   ├── App.tsx              ← Router + Providers
    │   ├── main.tsx             ← React entry point
    │   ├── context/
    │   │   ├── AuthContext.tsx       ← JWT auth state
    │   │   └── LanguageContext.tsx   ← EN/HI/KN i18n
    │   ├── layouts/
    │   │   ├── AppShell.tsx     ← Sidebar + mobile nav
    │   │   └── AuthLayout.tsx   ← Auth page wrapper
    │   ├── pages/
    │   │   ├── LandingPage.tsx        ← Home / marketing page
    │   │   ├── LoginPage.tsx
    │   │   ├── RegisterPage.tsx
    │   │   ├── DashboardPage.tsx      ← Charts + quick actions
    │   │   ├── SymptomPage.tsx        ← AI Symptom Checker
    │   │   ├── ImageAnalysisPage.tsx  ← Skin / X-ray / Prescription
    │   │   ├── VitalsPage.tsx         ← Vitals input + trends
    │   │   ├── MultimodalPage.tsx     ← Fusion assessment
    │   │   ├── ChatPage.tsx           ← Health chat assistant
    │   │   ├── HistoryPage.tsx        ← Assessment history
    │   │   ├── SettingsPage.tsx       ← Profile + preferences
    │   │   └── NotFoundPage.tsx
    │   └── components/
    │       ├── DisclaimerBanner.tsx
    │       ├── UrgencyBadge.tsx
    │       ├── FeatureImportanceChart.tsx
    │       └── Spinner.tsx
    ├── public/
    │   ├── manifest.json        ← PWA manifest
    │   ├── offline.html         ← Offline fallback page
    │   └── icons/               ← PWA app icons
    └── vite.config.ts           ← Vite + PWA + proxy config
```

---

## 🚀 How to Run

### Prerequisites
- Node.js 18+ (tested on v24)
- Python 3.10+ (tested on 3.12)
- MongoDB running locally OR a MongoDB Atlas URL

### Step 1 — Install Python dependencies

```powershell
cd f:\medi_sence\backend
pip install -r requirements.txt
```

### Step 2 — Configure environment

The file `f:\medi_sence\backend\.env` already exists with development defaults.
For MongoDB Atlas, update `MONGODB_URL`:

```env
MONGODB_URL=mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/medisense
```

### Step 3 — Start the backend

```powershell
cd f:\medi_sence\backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

✅ API docs: http://127.0.0.1:8000/docs

### Step 4 — Install frontend dependencies (first time only)

```powershell
cd f:\medi_sence\frontend
npm install
```

### Step 5 — Start the frontend

```powershell
cd f:\medi_sence\frontend
npm run dev
```

✅ App: http://localhost:5173

---

## 🌐 Application Pages

| URL | Page | Auth Required |
|-----|------|:---:|
| `/` | Landing Page | No |
| `/register` | Registration | No |
| `/login` | Login | No |
| `/dashboard` | Personalized Dashboard | ✅ |
| `/symptoms` | AI Symptom Checker | ✅ |
| `/image-analysis` | Medical Image Analysis | ✅ |
| `/vitals` | Vital Signs Monitoring | ✅ |
| `/multimodal` | Multimodal Assessment Engine | ✅ |
| `/chat` | Health Chat Assistant | ✅ |
| `/history` | Assessment History | ✅ |
| `/settings` | Profile & Settings | ✅ |

---

## 🤖 AI/ML Pipeline

```
User Input (Text + Image + Vitals)
        │
        ├── text_processor.py     → NLP features (keywords, severity, duration)
        ├── image_processor.py    → CNN + OCR (skin/X-ray/prescription)
        └── vital_processor.py    → Range checks + feature encoding
                │
                ▼
        fusion_engine.py          → Weighted late-fusion of modalities
                │
                ▼
        urgency_classifier.py     → LOW / MEDIUM / HIGH + red-flag overrides
                │
                ▼
        reasoning_engine.py       → Structured assessment generation
        recommendation_engine.py  → Personalized health recommendations
        explainability.py         → SHAP feature importance
```

---

## 📱 PWA Features

- Installable on Android and desktop (Chrome prompt)
- Offline fallback page when network is unavailable
- Workbox service worker auto-caches JS/CSS/HTML assets
- Health data is NEVER cached (API routes excluded)

---

## 🌍 Multilingual Support

Supports **English**, **Hindi (हिंदी)**, and **Kannada (ಕನ್ನಡ)** — switchable from the top bar.

---

## 👥 Project Team

Artificial Intelligence and Data Science Department
Engineering Mini-Project — Academic Year 2024-25
