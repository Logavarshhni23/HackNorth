from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.inference import PetitionTriageEngine, TriageResult
from backend.app.models.db_models import Petition

_engine_instance: PetitionTriageEngine | None = None


def get_triage_engine() -> PetitionTriageEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = PetitionTriageEngine()
    return _engine_instance


def run_triage_with_db_context(
    db: Session,
    text: str,
    location: str = "",
    language_hint: str | None = None,
    dup_threshold: float | None = None,
) -> TriageResult:
    engine = get_triage_engine()

    # Load existing petitions' embeddings for semantic duplicate check
    existing_rows = (
        db.query(
            Petition.petition_id,
            Petition.summary,
            Petition.location,
            Petition.assigned_department,
            Petition.status,
            Petition.embedding_json,
        )
        .order_by(Petition.id.desc())
        .limit(500)
        .all()
    )

    existing_petitions: list[dict[str, Any]] = []
    for row in existing_rows:
        try:
            emb = json.loads(row.embedding_json) if row.embedding_json else []
        except Exception:
            emb = []
        if emb:
            existing_petitions.append(
                {
                    "petition_id": row.petition_id,
                    "summary": row.summary,
                    "location": row.location,
                    "department": row.assigned_department,
                    "status": row.status,
                    "embedding": emb,
                }
            )

    return engine.triage_petition(
        text=text,
        location=location,
        language_hint=language_hint,
        existing_petitions=existing_petitions,
        dup_threshold=dup_threshold,
    )
