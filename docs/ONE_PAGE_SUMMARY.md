# CivicTriage — One-Page Summary, Tools & AI List

## 1. One-Page Project Summary

### Problem
Municipal and state grievance portals receive thousands of citizen petitions daily across English and regional languages. Manual triage leads to misrouted complaints, delayed emergency response, and duplicate tickets across the same ward. *(Context: State/UT governments received ~7.5 lakh grievances on CPGRAMS from Jan–Nov 2025 with an average disposal time of 64 days.)*

### Solution
**CivicTriage** is an end-to-end AI-assisted civic grievance triage platform that automatically:
1. **Detects language & script** (`en`, `ta`, `hi`, `te`, `mixed-ta-en` Tanglish, `mixed-hi-en` Hinglish).
2. **Routes to 1 of 6 civic departments** (`Water`, `Roads`, `Electricity`, `Sanitation`, `Health`, `Police`) with calibrated confidence scores.
3. **Scores urgency** (`Critical`, `High`, `Medium`, `Low`) with human-readable evidence cues (`urgency_reason`).
4. **Generates a factual one-line summary** preserving ward context.
5. **Detects semantic duplicates** using 384-d cosine similarity with ward (`+0.04`) and department (`+0.02`) awareness.
6. **Flags human review (`needs_human_review`)** when department confidence `< 60%`, urgency confidence `< 55%`, urgency is `Critical`, language is unsupported, or ML is in deterministic fallback mode.

### Implemented Platform Features
- **Citizen Portal (`frontend/`):** Grievance submission with sample presets, browser voice-to-text input, ward location selector, instant triage receipt (`PTN-2026-XXXXX`), and 5-stage status tracking timeline with citizen notifications.
- **Clerk & Admin Console (`frontend/`):** JWT RBAC login (`citizen`, `clerk`, `admin`), KPI strip, filterable triage queue, detailed inspection workspace (verbatim text, probability bars, duplicate candidates, department/urgency override, officer assignment, status updates), and **Analytics & Ward Complaint Hotspot Map**.
- **Backend & Persistence (`backend/`):** FastAPI REST APIs with SQLAlchemy ORM, zero-config SQLite by default, and PostgreSQL production DDL (`backend/migrations/001_initial_postgres.sql`).
- **Synthetic Data (`dataset/`):** 100% synthetic, zero-PII dataset (`SEED = 42`, zero `cluster_id` leakage across `train`/`val`/`test`). Updated generator (`dataset/generate_dataset.py`) builds **738** English petitions (`train=404`, `val=106`, `test=228`), **44** multilingual/code-mixed petitions, and **108** labeled duplicate evaluation pairs.

### Verified Model Results (`ml/artifacts/evaluation_metrics.json`, baseline `n=53` held-out run)
| Task | Split | Metric | Score |
|---|---|---|---:|
| **Department (6 classes)** | Held-out Test (`n=53`) | Accuracy / Macro F1 | **90.57%** / `0.8946` |
| **Urgency (4 classes)** | Held-out Test (`n=53`) | Accuracy / Macro F1 | **96.23%** / `0.9674` |
| **Duplicate Detection** | Pairs (`n=60`, thresh `0.60`) | F1 / Precision / Recall | **0.8000** / `93.33%` / `70.00%` |
| **Zero-Shot Multilingual** | `ta`, `hi`, `te`, code-mixed (`n=22`) | Dept / Urgency Acc | **68.18%** / `54.55%` |

*(Re-run `python -m ml.train` after installing `requirements.txt` to refresh `evaluation_metrics.json` on the expanded `test=228` split.)*

---

## 2. Tools & Tech Stack

| Layer | Tools & Libraries | Purpose |
|---|---|---|
| **Frontend** | React `18.3`, TypeScript `5.6`, Vite `6.0`, Tailwind CSS `4.0`, React Router `6.28`, Lucide React | Citizen & Clerk/Admin web interfaces, SVG ward hotspot map |
| **Voice Input** | Browser Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) | Client-side speech-to-text grievance entry |
| **Backend API** | Python `3.11+`, FastAPI `>=0.115`, Uvicorn `>=0.32`, Pydantic v2 | REST endpoints, OpenAPI docs (`/docs`), schema validation |
| **Auth & Security** | `python-jose[cryptography]` (HS256 JWT), `passlib[bcrypt]`, `bcrypt==4.0.1` | Token auth and role-based access control |
| **Database** | SQLAlchemy `>=2.0.35`, SQLite (default dev), PostgreSQL (`psycopg2-binary`) | Persistent petitions, action history, notifications, users |
| **Testing & QA** | `pytest >=8.3`, `httpx >=0.27`, `tsc -b && vite build` | ML pipeline, leakage, RBAC, and E2E API integration tests |

---

## 3. AI & NLP Stack

### Currently Implemented in Codebase
| Component | Model / Library | Role |
|---|---|---|
| **Sentence Embeddings** | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (Apache-2.0, `sentence-transformers >=3.0`) | Encodes English, Tamil, Hindi, Telugu & code-mixed text into 384-d L2-normalized vectors |
| **Classifiers** | `scikit-learn` `LogisticRegression` (BSD-3, `>=1.5`) | Calibrated multi-class prediction for Department (`C=8.0`) and Urgency (`C=5.0`) |
| **Duplicate Matcher** | NumPy cosine similarity + location/department boost | Ranks semantically similar petitions (`>= threshold`) within and across wards |
| **Language & Preprocessing** | `langdetect` (`>=1.0.9`), Unicode script ranges, Tanglish/Hinglish markers | Deterministic Indic script detection + NFKC normalization |
| **Explainability & Summary** | Regex severity cue extractor + extractive clause summarizer | Generates `urgency_reason` and one-line summaries; deterministic keyword fallback if offline |

### Planned AI Add-ons (Roadmap — Not Yet Integrated)
- **AI4Bharat `IndicTrans2` & `IndicBERT` (MIT):** Translate/normalize Tamil, Hindi, and Telugu grievances or fine-tune Indic representations to improve regional-language accuracy beyond zero-shot (`68.18%` → `>85%`).
- **AI4Bharat `IndicVoices`:** Replace browser Web Speech API with dedicated Indic ASR for regional accents and noisy environments.
