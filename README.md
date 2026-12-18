# CivicTriage — Petition Triage Engine for Citizen Grievances

An end-to-end AI-powered civic grievance triage platform built with **React + TypeScript + Tailwind CSS**, **FastAPI + SQLAlchemy**, and **Sentence-Transformers (`paraphrase-multilingual-MiniLM-L12-v2`) + scikit-learn**.

## Architecture

```
petition-triage-engine/
├── dataset/                  # Deterministic synthetic generator (seed=42) & leakage-free splits
├── ml/                       # Preprocessing, language detection, training, & inference engine
│   └── artifacts/            # Saved joblib classifiers, metadata & evaluation_metrics.json
├── backend/                  # FastAPI REST API, JWT RBAC auth, SQLAlchemy models & Postgres SQL
│   └── migrations/           # PostgreSQL DDL migration (001_initial_postgres.sql)
├── frontend/                 # React 18 + TypeScript + Vite + Tailwind CSS v4 (Citizen & Clerk UIs)
├── tests/                    # Automated ML pipeline & FastAPI E2E integration tests
└── docs/                     # API docs, Dataset docs, Model Eval Report, QA Report, Demo Script
```

## Prerequisites
- **Python 3.11+** (tested on Python 3.14)
- **Node.js 20+** and **npm 10+**
- **PostgreSQL 15+** (optional for production; zero-config SQLite is used automatically by default)

## Setup & Run Commands

### 1. Backend & ML Setup
```bash
cd petition-triage-engine
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt

# Generate synthetic dataset (334 English + 22 multilingual petitions)
python dataset/generate_dataset.py

# Train & evaluate ML models (downloads paraphrase-multilingual-MiniLM-L12-v2 on first run)
python -m ml.train
```

### 2. Environment Variables & Database Setup
Copy `.env.example` to `.env` if customizing:
- Default (`SQLite`): works out-of-the-box at `backend/petition_triage.db` with automatic schema creation & seed data.
- **PostgreSQL**: create database `petition_triage`, run `backend/migrations/001_initial_postgres.sql`, and set:
  ```env
  DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/petition_triage
  SECRET_KEY=your-secure-random-secret
  ```

### 3. Start Backend Server
```bash
# From project root (petition-triage-engine):
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
API docs available at `http://127.0.0.1:8000/docs`.

### 4. Start Frontend Dev Server
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Demo Accounts
| Role | Email | Password |
|---|---|---|
| Senior Triage Clerk | `clerk@civic.gov.in` | `Clerk@2026` |
| Municipal Commissioner (Admin) | `admin@civic.gov.in` | `Admin@2026` |
| Citizen | `citizen@example.com` | `Citizen@2026` |

## Testing Commands
```bash
# Run all ML & API integration tests
.\.venv\Scripts\python.exe -m pytest -v

# Frontend TypeScript & production build check
cd frontend && npm run build
```

## Deployment
- **Backend:** Run behind Gunicorn/Uvicorn workers (`uvicorn backend.app.main:app --host 0.0.0.0 --port 8000`) with `DATABASE_URL` pointing to managed PostgreSQL and `ENVIRONMENT=production`.
- **Frontend:** Run `npm run build` in `frontend/` and serve `frontend/dist/` via Nginx, Cloudflare Pages, or Vercel with `/api` proxied to the FastAPI backend.
