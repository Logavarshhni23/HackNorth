# Feature Status Matrix — Petition Triage Engine

| # | Requirement | Status | Verification & Notes |
|---|---|---|---|
| 1 | Synthetic dataset (200+ English petitions, 6 depts, urgency, duplicate pairs) | **Implemented & Tested** | `dataset/generate_dataset.py` (seed=42) produces 334 English + 22 multilingual petitions + 60 duplicate pairs with 0 cluster leakage. |
| 2 | Text preprocessing & language detection | **Implemented & Tested** | `ml/preprocessing.py` detects `en`, `ta`, `hi`, `te`, `mixed-ta-en`, `mixed-hi-en`, plus unsupported/empty handling. |
| 3 | Department classification (6 departments) | **Implemented & Tested** | `paraphrase-multilingual-MiniLM-L12-v2` + `LogisticRegression` (90.57% test acc, 0.8946 macro F1) + honest deterministic fallback if offline. |
| 4 | Urgency classification with evidence-based reason | **Implemented & Tested** | 4-class classifier (96.23% test acc, 0.9674 macro F1) + regex severity cue extraction for `urgency_reason`. |
| 5 | Factual one-line petition summaries | **Implemented & Tested** | Extractive core-clause summarizer with ward/language context (`ml/inference.py`). |
| 6 | Semantic duplicate detection (embeddings + cosine sim + location/dept) | **Implemented & Tested** | Cosine similarity over 384-d embeddings with location (`+0.04`) & dept (`+0.02`) awareness (0.80 F1 at 0.60 threshold). |
| 7 | Citizen portal (submit, language, location, ID, track timeline) | **Implemented & Tested** | React Citizen Submit & Track pages connected to `POST /api/petitions` and `GET /api/petitions/{id}`. |
| 8 | Clerk/Admin dashboard (filter, search, inspect, override, assign, status) | **Implemented & Tested** | React Clerk Queue, Detail Workspace, & Analytics pages backed by JWT RBAC APIs. |
| 9 | PostgreSQL persistence + schema/migrations + secure APIs | **Implemented & Tested** | `backend/migrations/001_initial_postgres.sql` + SQLAlchemy models supporting PostgreSQL & zero-config SQLite. |
| 10 | Multilingual Tamil, Hindi, Telugu & code-mixed support | **Implemented & Tested** | Native script + Tanglish/Hinglish detection and zero-shot multilingual embeddings (68.18% zero-shot dept acc). |
| 11 | Stretch: Voice-to-text, Hotspot map, Status notifications | **Implemented & Tested** | Browser Web Speech API voice input, SVG ward hotspot map from lat/lng, and DB-persisted citizen notifications. |
| 12 | Human review flagging for critical / low-confidence cases | **Implemented & Tested** | Automatic `needs_human_review` flag when dept conf < 60%, urgency conf < 55%, Critical, or unsupported language. |
