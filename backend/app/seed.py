from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from backend.app.auth import hash_password
from backend.app.models.db_models import ActionHistory, Notification, Petition, User
from backend.app.services.triage_service import get_triage_engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def seed_database(db: Session) -> None:
    # 1. Seed demo users idempotently
    demo_users = [
        ("clerk@civic.gov.in", "Priya Sundaram (Senior Triage Clerk)", "Clerk@2026", "clerk", None),
        ("admin@civic.gov.in", "Arjun Natarajan (Municipal Commissioner)", "Admin@2026", "admin", None),
        ("citizen@example.com", "Karthik Subramanian", "Citizen@2026", "citizen", None),
    ]
    for email, name, pwd, role, dept in demo_users:
        if not db.query(User).filter(User.email == email).first():
            db.add(
                User(
                    email=email,
                    full_name=name,
                    password_hash=hash_password(pwd),
                    role=role,
                    department=dept,
                )
            )
    db.commit()

    # 2. Seed initial petitions if DB is empty
    if db.query(Petition).count() > 0:
        return

    test_path = PROJECT_ROOT / "dataset" / "test.json"
    if not test_path.exists():
        return

    records = json.loads(test_path.read_text(encoding="utf-8"))[:24]
    engine = get_triage_engine()
    existing_for_dup: list[dict] = []
    now = datetime.now(timezone.utc)

    statuses = ["Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Submitted"]
    officers = ["Er. S. Raghavan", "Insp. M. Kavitha", "Dr. R. Meenakshi", "Er. V. Balaji", None]

    for i, rec in enumerate(records, start=1):
        triage = engine.triage_petition(
            text=rec["text"],
            location=rec["location"],
            language_hint=rec.get("language"),
            existing_petitions=existing_for_dup,
        )
        pid = f"PTN-2026-{i:05d}"
        created_ts = now - timedelta(days=(len(records) - i) // 4, hours=(i * 3) % 24)
        st = statuses[i % len(statuses)]
        officer = officers[i % len(officers)] if st in {"Assigned", "In Progress", "Resolved"} else None

        dups_payload = [
            {
                "petition_id": d.petition_id,
                "summary": d.summary,
                "location": d.location,
                "department": d.department,
                "status": d.status,
                "raw_similarity": d.raw_similarity,
                "adjusted_score": d.adjusted_score,
                "same_location": d.same_location,
                "same_department": d.same_department,
            }
            for d in triage.duplicates
        ]

        petition = Petition(
            petition_id=pid,
            original_text=rec["text"],
            cleaned_text=triage.cleaned_text,
            language_hint=rec.get("language"),
            detected_language=triage.detected_language,
            language_name=triage.language_name,
            language_confidence=triage.language_confidence,
            is_supported_language=triage.is_supported_language,
            location=rec["location"],
            ward=rec.get("ward"),
            city=rec.get("city"),
            lat=rec.get("lat"),
            lng=rec.get("lng"),
            citizen_name="Karthik Subramanian" if i % 3 == 0 else f"Citizen #{100 + i}",
            citizen_contact="citizen@example.com" if i % 3 == 0 else None,
            predicted_department=triage.department,
            department_confidence=triage.department_confidence,
            department_probabilities_json=json.dumps(triage.department_probabilities),
            predicted_urgency=triage.urgency,
            urgency_confidence=triage.urgency_confidence,
            urgency_reason=triage.urgency_reason,
            summary=triage.summary,
            needs_human_review=triage.needs_human_review if st == "Submitted" else False,
            review_reasons_json=json.dumps(triage.review_reasons),
            model_mode=triage.model_mode,
            assigned_department=triage.department,
            final_urgency=triage.urgency,
            assigned_officer=officer,
            status=st,
            embedding_json=json.dumps(triage.embedding),
            duplicates_json=json.dumps(dups_payload),
            created_at=created_ts,
            updated_at=created_ts + timedelta(hours=2),
        )
        db.add(petition)
        db.flush()

        db.add(
            ActionHistory(
                petition_id=pid,
                actor_email="citizen-portal",
                actor_role="citizen",
                action_type="SUBMITTED",
                new_value="Submitted",
                note=f"AI Triage ({triage.model_mode}): {triage.department} ({int(triage.department_confidence * 100)}%) | {triage.urgency}",
                created_at=created_ts,
            )
        )
        if st != "Submitted":
            db.add(
                ActionHistory(
                    petition_id=pid,
                    actor_email="clerk@civic.gov.in",
                    actor_role="clerk",
                    action_type="STATUS_UPDATED",
                    old_value="Submitted",
                    new_value=st,
                    note=f"Verified and routed to {triage.department} department.",
                    created_at=created_ts + timedelta(hours=2),
                )
            )
        db.add(
            Notification(
                petition_id=pid,
                recipient_contact=petition.citizen_contact,
                channel="in_app",
                message=f"Petition {pid} status: {st} ({triage.department}).",
                created_at=created_ts + timedelta(hours=2),
            )
        )

        if triage.embedding:
            existing_for_dup.append(
                {
                    "petition_id": pid,
                    "summary": triage.summary,
                    "location": rec["location"],
                    "department": triage.department,
                    "status": st,
                    "embedding": triage.embedding,
                }
            )

    db.commit()
