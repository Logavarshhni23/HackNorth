# QA & End-to-End Testing Report

## 1. Automated Test Execution Summary

| Test Suite | Command | Result | Details |
|---|---|---|---|
| **ML & API Integration Suite** | `.\.venv\Scripts\python.exe -m pytest -v` | **8 / 8 PASSED** (61.15s) | Covered dataset leakage, language detection, unseen 6-dept classification, duplicate detection, fallback mode, E2E citizen->clerk->citizen journey, multilingual inputs, validation & RBAC. |
| **Frontend TypeScript & Build** | `cd frontend && npm run build` | **PASSED** (5.17s) | `tsc -b && vite build` compiled 1590 modules cleanly with 0 TypeScript or bundling errors. |

## 2. Verified User Journeys & Edge Cases
- **End-to-End Citizen -> Clerk -> Citizen Flow (`test_full_citizen_and_clerk_e2e_journey`)**:
  - Submitted new English grievance (`POST /api/petitions`) -> verified `201 Created`, unique `PTN-2026-XXXXX` ID, `detected_language="en"`, `predicted_department="Water"`, `urgency_reason`, `summary`, and DB persistence.
  - Submitted paraphrased duplicate -> verified semantic duplicate match returned.
  - Logged in as Clerk (`POST /api/auth/login`) -> filtered queue (`GET /api/petitions`) -> inspected detail (`GET /api/petitions/{id}/detail`) -> assigned officer & saved triage (`PATCH /api/petitions/{id}/triage`) -> updated status to `In Progress` (`PATCH /api/petitions/{id}/status`).
  - Tracked petition (`GET /api/petitions/{id}`) -> verified updated status `In Progress` and citizen notifications.
- **Multilingual & Edge Cases (`test_multilingual_and_validation_edge_cases`, `test_ml_pipeline.py`)**:
  - Tamil (`ta`), Hindi (`hi`), Telugu (`te`), Tanglish (`mixed-ta-en`), Hinglish (`mixed-hi-en`).
  - Empty / whitespace / <10-char text -> `422 Unprocessable Entity`.
  - >5000-char text -> `422 Unprocessable Entity`.
  - Missing location -> gracefully defaults to `"Unspecified Location"`.
  - Non-existent petition ID -> `404 Not Found`.
  - Unauthenticated clerk endpoint -> `401 Unauthorized`; citizen token on clerk endpoint -> `403 Forbidden`.
  - Missing ML artifacts -> honest `model_mode="fallback"` with `needs_human_review=True`.

## 3. Issues Discovered & Fixed During QA
1. **Missing `email-validator` for Pydantic `EmailStr`:** Caught during initial `pytest` collection; installed `email-validator` and added it to `requirements.txt`.
2. **Short English text misclassified as Afrikaans (`af`) by `langdetect`:** Fixed in `ml/preprocessing.py` by setting `DetectorFactory.seed = 0` and adding an English civic-word safeguard before statistical `langdetect`.

## 4. Remaining Limitations
- **Local PostgreSQL Service:** `psql` / PostgreSQL server is not installed on this machine, so runtime verification used the SQLite engine (`sqlite:///./backend/petition_triage.db`), while full PostgreSQL DDL (`backend/migrations/001_initial_postgres.sql`) and `psycopg2-binary` support are included.
- **Zero-Shot Multilingual Urgency:** Classifiers are trained on English embeddings, so zero-shot Tamil/Hindi/Telugu urgency accuracy is 54.55% (tending toward conservative `Critical` predictions, which safely triggers human review).
