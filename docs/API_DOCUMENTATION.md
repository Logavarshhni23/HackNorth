# API Documentation — CivicTriage Petition Triage Engine

Base URL (local development): `http://127.0.0.1:8000`
Interactive OpenAPI / Swagger Docs: `http://127.0.0.1:8000/docs`

## Authentication

Clerk/Admin endpoints require a Bearer JWT token obtained from `POST /api/auth/login`.

### `POST /api/auth/login`
Authenticate a citizen, clerk, or admin account.
- **Request Body:**
  ```json
  { "email": "clerk@civic.gov.in", "password": "Clerk@2026" }
  ```
- **Response (`200 OK`):**
  ```json
  {
    "access_token": "<jwt>",
    "token_type": "bearer",
    "user": { "id": 1, "email": "clerk@civic.gov.in", "full_name": "Priya Sundaram", "role": "clerk" }
  }
  ```

### `POST /api/auth/register`
Register a new citizen account (`role = "citizen"`).

### `GET /api/auth/me`
Return current authenticated user profile (requires Bearer token).

---

## Citizen Portal Endpoints

### `POST /api/petitions`
Submit a new civic grievance. Runs the full ML triage pipeline synchronously: text cleaning, language detection, department classification, urgency prediction + evidence reason, one-line summary, semantic duplicate search, and human-review flagging.
- **Request Body:**
  ```json
  {
    "text": "Sewage water is mixing with the drinking water pipeline in T. Nagar, Ward 136, Chennai.",
    "language_hint": "en",
    "location": "T. Nagar, Ward 136, Chennai",
    "citizen_name": "Karthik S.",
    "citizen_contact": "citizen@example.com"
  }
  ```
- **Validation:** `text` must be 10–5000 non-whitespace characters (`422` otherwise).
- **Response (`201 Created`):** Returns `PetitionCitizenTrackOut` with unique `petition_id` (`PTN-2026-XXXXX`), AI triage results, `duplicates[]`, `actions[]`, and `notifications[]`.

### `GET /api/petitions/{petition_id}`
Public citizen tracking endpoint returning status timeline, assigned department, assigned officer, official action history, and notifications (`404` if not found).

---

## Clerk / Admin Endpoints (Requires `clerk` or `admin` role)

### `GET /api/petitions`
Paginated, filterable triage queue.
- **Query Params:** `department`, `urgency`, `status`, `needs_review` (`true`/`false`), `search`, `page` (default `1`), `page_size` (default `15`).

### `GET /api/petitions/{petition_id}/detail`
Full clerk inspection payload including `original_text`, `cleaned_text`, `department_probabilities`, `urgency_confidence`, `urgency_reason`, `duplicates[]`, and `actions[]`.

### `PATCH /api/petitions/{petition_id}/triage`
Human-in-the-loop correction & officer assignment. Logs `DEPARTMENT_OVERRIDE`, `URGENCY_OVERRIDE`, or `OFFICER_ASSIGNED` to `action_history` and notifies the citizen.

### `PATCH /api/petitions/{petition_id}/status`
Update resolution status (`Submitted`, `Under Review`, `Assigned`, `In Progress`, `Resolved`, `Rejected`) with an optional citizen-visible remark.

### `GET /api/analytics/overview`
Returns KPIs, department distribution, urgency breakdown, status pipeline, daily intake trends, and ward-level geographic hotspots.

### `GET /api/health`
Returns database connectivity, dialect (`sqlite` / `postgresql`), and ML model mode (`ml` / `fallback`).
