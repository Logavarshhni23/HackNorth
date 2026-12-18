# CivicTriage — AI-Powered Petition Triage Engine

**CivicTriage** is an end-to-end AI-powered civic grievance triage platform built to help municipal and government departments process, prioritize, and resolve citizen petitions efficiently. It automatically detects language, classifies petitions by department and urgency with evidence-based reasoning, detects semantic duplicates, and routes uncertain or critical cases for human-in-the-loop clerk review.

## Key Features

- **Department Classification:** Categorizes petitions across 6 civic departments (`Water`, `Roads`, `Electricity`, `Sanitation`, `Health`, `Police`) with calibrated confidence scores.
- **Urgency Detection & Evidence Cues:** Predicts 4 urgency tiers (`Critical`, `High`, `Medium`, `Low`) alongside transparent severity-cue explanations (`urgency_reason`).
- **Semantic Duplicate Detection:** Computes 384-d cosine similarity across embeddings with ward (`+0.04`) and department (`+0.02`) awareness to surface duplicate complaints.
- **Multilingual & Code-Mixed Support:** Detects English (`en`), Tamil (`ta`), Hindi (`hi`), Telugu (`te`), Tanglish (`mixed-ta-en`), and Hinglish (`mixed-hi-en`) using Unicode script ranges, lexical markers, `langdetect`, and multilingual embeddings.
- **Voice Input:** Supports live microphone speech-to-text in the Citizen Portal via the browser **Web Speech API** (`SpeechRecognition` / `webkitSpeechRecognition`).
- **Human-in-the-Loop Guardrails:** Automatically sets `needs_human_review` when department confidence `< 60%`, urgency confidence `< 55%`, urgency is `Critical`, language is unsupported, or ML is in deterministic fallback mode.
- **Citizen Portal:** Submit grievances, get instant triage receipts (`PTN-2026-XXXXX`), and track a 5-stage status timeline with DB-persisted notifications.
- **Clerk & Admin Console:** JWT RBAC-protected queue with filtering, department/urgency overrides, field officer assignment, analytics, and a geocoded **Ward Complaint Hotspot Map**.

## Tech Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS v4, React Router, Lucide React, Web Speech API
- **Backend & Auth:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, JWT (`python-jose`), `passlib[bcrypt]`
- **Database:** SQLAlchemy 2.0, zero-config SQLite (default local dev), PostgreSQL (`psycopg2-binary` + SQL migration)
- **ML & NLP:** `sentence-transformers` (`paraphrase-multilingual-MiniLM-L12-v2`), `scikit-learn` (`LogisticRegression`), NumPy, `langdetect`, `joblib`
- **Testing:** `pytest`, `httpx`, TypeScript + Vite build verification

## Model Evaluation

Metrics below are from the saved baseline evaluation in [`ml/artifacts/evaluation_metrics.json`](ml/artifacts/evaluation_metrics.json) (`train=228`, `val=53`, `test=53`, `multilingual_test=22`, `duplicate_pairs=60`, `0` cluster leakage):

| Component | Split / Setting | Evaluation Result |
|---|---|---:|
| **Department Classification (6 classes)** | Held-out Test (`n=53`) | **90.57%** acc (`0.8946` Macro F1) |
| **Urgency Classification (4 classes)** | Held-out Test (`n=53`) | **96.23%** acc (`0.9674` Macro F1) |
| **Semantic Duplicate Detection** | Pairs (`n=60`, threshold `0.60`) | **0.8000 F1** (`93.33%` prec / `70.00%` rec) |
| **Zero-Shot Multilingual (Department)** | `ta`, `hi`, `te`, code-mixed (`n=22`) | **68.18%** acc (`0.6913` Macro F1) |
| **Zero-Shot Multilingual (Urgency)** | `ta`, `hi`, `te`, code-mixed (`n=22`) | **54.55%** acc (`0.5069` Macro F1) |

*Note: `dataset/generate_dataset.py` has since been expanded to generate `738` English petitions (`train=404`, `val=106`, `test=228`), `44` multilingual petitions, and `108` duplicate pairs. Run `python -m ml.train` after installing dependencies to refresh `ml/artifacts/` for the expanded split.*

## Limitations and Future Improvements

- **Cross-Department Keyword Overlap:** Similar civic wording can cause errors (for example, `Water` requests for *"routine cleaning of the community sump"* were predicted as `Sanitation`, and some `Police` petitions mentioning *"hospitalized"* or *"senior citizen"* were predicted as `Health`).
- **Zero-Shot Multilingual Drop:** Because classifiers are trained on English embeddings, zero-shot Tamil/Hindi/Telugu/code-mixed accuracy is lower (`68.18%` dept). Low-confidence, `Critical`, and unsupported-language cases are automatically flagged via `needs_human_review` for manual clerk verification.

Planned next steps:
- Adding native and code-mixed Tamil, Hindi, and Telugu training samples.
- Integrating **AI4Bharat `IndicTrans2` and `IndicBERT`** for regional-language normalization and higher-accuracy Indic classification.
- Upgrading browser voice input to **AI4Bharat `IndicVoices`** for regional accents and noisy environments.
- Extending in-portal status notifications and the ward hotspot map with external SMS/WhatsApp/email alerts and live GIS tiles.

## Installation and Setup

### Prerequisites
- **Python 3.11+**
- **Node.js 20+** and **npm 10+**
- **PostgreSQL 15+** *(optional — SQLite at `backend/petition_triage.db` is used automatically by default)*

### 1. Backend & ML Setup

```bash
git clone <repository-url>
cd petition-triage-engine

python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

*(Optional)* Regenerate the synthetic dataset and retrain/evaluate the ML models (downloads `paraphrase-multilingual-MiniLM-L12-v2` on first run):

```bash
python dataset/generate_dataset.py
python -m ml.train
```

### 2. Environment Variables (Optional)

Copy `.env.example` to `.env` if customizing settings. By default, SQLite runs zero-config out of the box. For PostgreSQL, create database `petition_triage`, apply `backend/migrations/001_initial_postgres.sql`, and set `DATABASE_URL` and `SECRET_KEY` in `.env`.

### 3. Run the Backend Server

From the project root (`petition-triage-engine`):

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

Interactive API docs: `http://127.0.0.1:8000/docs`

### 4. Run the Frontend Dev Server

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### Demo Accounts

| Role | Email | Password |
|---|---|---|
| Senior Triage Clerk | `clerk@civic.gov.in` | `Clerk@2026` |
| Municipal Commissioner (Admin) | `admin@civic.gov.in` | `Admin@2026` |
| Citizen | `citizen@example.com` | `Citizen@2026` |

## Project Structure

```text
petition-triage-engine/
├── backend/
│   ├── app/
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── routers/          # auth, petitions, and analytics endpoints
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # Triage engine service wrapper
│   │   ├── auth.py           # JWT + bcrypt RBAC helpers
│   │   ├── config.py         # Settings management
│   │   ├── database.py       # SQLite / PostgreSQL engine & session
│   │   ├── main.py           # FastAPI app & lifespan seeding
│   │   └── seed.py           # Demo users & initial petition seeding
│   └── migrations/
│       └── 001_initial_postgres.sql
├── dataset/
│   ├── generate_dataset.py   # Deterministic synthetic generator (SEED=42)
│   ├── petitions_all.json
│   ├── train.json / val.json / test.json
│   ├── multilingual_test.json
│   └── duplicate_pairs_test.json
├── docs/
│   ├── API_DOCUMENTATION.md
│   ├── DATASET_DOCUMENTATION.md
│   ├── HACKATHON_DEMO_SCRIPT.md
│   ├── MODEL_EVALUATION_REPORT.md
│   ├── ONE_PAGE_SUMMARY.md
│   └── QA_TESTING_REPORT.md
├── frontend/
│   ├── src/
│   │   ├── api/              # Typed API client
│   │   ├── components/       # Navbar & status badges
│   │   └── pages/            # Citizen Submit/Track & Clerk Login/Dashboard/Detail/Analytics
│   ├── package.json
│   └── vite.config.ts
├── ml/
│   ├── artifacts/            # Saved joblib classifiers, metadata & evaluation_metrics.json
│   ├── inference.py          # Real-time triage, summary, cues, duplicates & fallback
│   ├── preprocessing.py      # Unicode/lexical language detection & text cleaning
│   └── train.py              # Embedding extraction, classifier training & evaluation
├── tests/
│   ├── test_api_integration.py
│   └── test_ml_pipeline.py
├── .env.example
├── .gitignore
├── FEATURE_STATUS.md
├── requirements.txt
└── README.md
```

## Run Tests & Build Check

```powershell
# ML pipeline & FastAPI E2E integration tests (from project root)
.\.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript & production build check
cd frontend
npm run build
```

## Impact

CivicTriage reduces manual petition sorting, flags life-safety emergencies with transparent evidence cues, groups duplicate ward complaints automatically, and supports multilingual citizen submissions for faster, more accountable grievance redressal.

**Built for HackNorth – Polar Edition | Problem Statement 1.3**
