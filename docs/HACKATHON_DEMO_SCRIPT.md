# Hackathon Demo Script (3-Minute Live Walkthrough)

## 1. Problem & Solution (20s)
- **Problem:** Municipal offices receive thousands of English & regional-language grievances daily. Manual triage causes misrouting, missed emergencies, and duplicate work.
- **Solution:** **CivicTriage** — an AI-assisted Petition Triage Engine using multilingual sentence embeddings (`paraphrase-multilingual-MiniLM-L12-v2`), calibrated classifiers, evidence-based urgency reasoning, and semantic duplicate detection with human-in-the-loop clerk verification.

## 2. Citizen Portal Demo (60s)
1. Open `http://localhost:5173`.
2. Click **"Water (Critical)"** sample or type a new English grievance (e.g., *"Sewage water is mixing with drinking water in T. Nagar Ward 136"*). Mention **Voice Input** button (Web Speech API).
3. Submit -> Show instant **Petition ID (`PTN-2026-XXXXX`)**, **Language Detection**, **Department (`Water`) + Confidence**, **Urgency (`Critical`) + Evidence Reason**, **One-Line Summary**, and **Similar Existing Petitions** detected via cosine similarity.
4. Click **"Tamil (குடிநீர்)"** sample and submit -> Show zero-shot multilingual classification in Tamil!
5. Click **"Track Petition Status Timeline"** -> Show the 5-stage citizen timeline.

## 3. Clerk / Admin Console Demo (70s)
1. Navigate to **Clerk Console** -> Click **"Senior Triage Clerk"** demo button (`clerk@civic.gov.in` / `Clerk@2026`) -> Sign In.
2. Show KPI strip (**Total, Pending Review, Active Critical, Resolved, AI Agreement Rate**) and filter by **Needs Review** or **Critical**.
3. Click **Inspect** on the newly submitted petition:
   - Show verbatim original text, Department Probability bars, Urgency explanation, and Semantic Duplicate Matches with cosine similarity & Same Ward badge.
   - Assign field officer (e.g., `Er. S. Raghavan`) and click **Confirm & Save Triage**.
   - Update status to **In Progress** with a citizen-visible remark.
4. Open **Analytics & Hotspots** -> Show Department Distribution, Urgency Breakdown, Daily Trend, and the **Ward Complaint Hotspot Map**.

## 4. Closing (30s)
- Highlight **zero duplicate leakage** across dataset splits, **honest deterministic fallback** if ML is offline, **PostgreSQL + SQLAlchemy** schema, and **all automated ML + API tests passing**.
