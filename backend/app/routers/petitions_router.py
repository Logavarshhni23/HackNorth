from __future__ import annotations

import json
import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.app.auth import get_current_user_optional, require_clerk
from backend.app.database import get_db
from backend.app.models.db_models import ActionHistory, Notification, Petition, User
from backend.app.schemas.schemas import (
    ActionHistoryOut,
    DuplicateMatchOut,
    NotificationOut,
    PetitionCitizenTrackOut,
    PetitionCreate,
    PetitionDetailOut,
    PetitionListItemOut,
    PetitionListResponse,
    StatusUpdate,
    TriageUpdate,
)
from backend.app.services.triage_service import run_triage_with_db_context

router = APIRouter(prefix="/api/petitions", tags=["Petitions"])

# Known Chennai/TN ward coordinate lookup for geocoding location strings when lat/lng not provided
KNOWN_COORDS = {
    "t. nagar": (13.0418, 80.2341, "Ward 136", "Chennai"),
    "velachery": (12.9815, 80.2180, "Ward 179", "Chennai"),
    "adyar": (13.0012, 80.2565, "Ward 175", "Chennai"),
    "anna nagar": (13.0850, 80.2101, "Ward 101", "Chennai"),
    "tambaram": (12.9249, 80.1000, "Ward 24", "Chengalpattu"),
    "mylapore": (13.0368, 80.2676, "Ward 125", "Chennai"),
    "kodambakkam": (13.0521, 80.2255, "Ward 132", "Chennai"),
    "guindy": (13.0067, 80.2206, "Ward 170", "Chennai"),
    "perambur": (13.1187, 80.2332, "Ward 69", "Chennai"),
    "sholinganallur": (12.9010, 80.2279, "Ward 197", "Chennai"),
    "porur": (13.0382, 80.1565, "Ward 151", "Chennai"),
    "ambattur": (13.1143, 80.1548, "Ward 82", "Chennai"),
}


def _infer_geo(location: str, ward: str | None, city: str | None, lat: float | None, lng: float | None):
    if lat is not None and lng is not None:
        return ward, city, lat, lng
    low = (location or "").lower()
    for key, (k_lat, k_lng, k_ward, k_city) in KNOWN_COORDS.items():
        if key in low:
            return ward or k_ward, city or k_city, k_lat, k_lng
    return ward, city, lat, lng


def _next_petition_id(db: Session) -> str:
    max_id = db.query(func.max(Petition.id)).scalar() or 0
    return f"PTN-2026-{max_id + 1:05d}"


def _serialize_citizen(p: Petition) -> PetitionCitizenTrackOut:
    dups = [DuplicateMatchOut(**d) for d in json.loads(p.duplicates_json or "[]")]
    review_reasons = json.loads(p.review_reasons_json or "[]")
    return PetitionCitizenTrackOut(
        petition_id=p.petition_id,
        original_text=p.original_text,
        detected_language=p.detected_language,
        language_name=p.language_name,
        language_confidence=p.language_confidence,
        is_supported_language=p.is_supported_language,
        location=p.location,
        predicted_department=p.predicted_department,
        department_confidence=p.department_confidence,
        assigned_department=p.assigned_department,
        predicted_urgency=p.predicted_urgency,
        final_urgency=p.final_urgency,
        urgency_reason=p.urgency_reason,
        summary=p.summary,
        status=p.status,
        assigned_officer=p.assigned_officer,
        needs_human_review=p.needs_human_review,
        review_reasons=review_reasons,
        model_mode=p.model_mode,
        duplicates=dups,
        actions=[ActionHistoryOut.model_validate(a) for a in p.actions],
        notifications=[NotificationOut.model_validate(n) for n in p.notifications],
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


def _serialize_detail(p: Petition) -> PetitionDetailOut:
    base = _serialize_citizen(p)
    return PetitionDetailOut(
        **base.model_dump(),
        cleaned_text=p.cleaned_text,
        department_probabilities=json.loads(p.department_probabilities_json or "{}"),
        urgency_confidence=p.urgency_confidence,
        citizen_name=p.citizen_name,
        citizen_contact=p.citizen_contact,
        duplicate_of_id=p.duplicate_of_id,
        lat=p.lat,
        lng=p.lng,
    )


@router.post("", response_model=PetitionCitizenTrackOut, status_code=status.HTTP_201_CREATED)
def submit_petition(
    payload: PetitionCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    triage = run_triage_with_db_context(
        db=db,
        text=payload.text,
        location=payload.location,
        language_hint=payload.language_hint,
        dup_threshold=payload.duplicate_threshold,
    )

    ward, city, lat, lng = _infer_geo(payload.location, payload.ward, payload.city, payload.lat, payload.lng)
    pid = _next_petition_id(db)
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
        original_text=payload.text,
        cleaned_text=triage.cleaned_text,
        language_hint=payload.language_hint,
        detected_language=triage.detected_language,
        language_name=triage.language_name,
        language_confidence=triage.language_confidence,
        is_supported_language=triage.is_supported_language,
        location=payload.location.strip() or "Unspecified Location",
        ward=ward,
        city=city,
        lat=lat,
        lng=lng,
        citizen_name=payload.citizen_name or (current_user.full_name if current_user else "Citizen"),
        citizen_contact=payload.citizen_contact or (current_user.email if current_user else None),
        user_id=current_user.id if current_user else None,
        predicted_department=triage.department,
        department_confidence=triage.department_confidence,
        department_probabilities_json=json.dumps(triage.department_probabilities),
        predicted_urgency=triage.urgency,
        urgency_confidence=triage.urgency_confidence,
        urgency_reason=triage.urgency_reason,
        summary=triage.summary,
        needs_human_review=triage.needs_human_review,
        review_reasons_json=json.dumps(triage.review_reasons),
        model_mode=triage.model_mode,
        assigned_department=triage.department,
        final_urgency=triage.urgency,
        status="Submitted",
        embedding_json=json.dumps(triage.embedding),
        duplicates_json=json.dumps(dups_payload),
    )
    db.add(petition)
    db.flush()

    db.add(
        ActionHistory(
            petition_id=pid,
            actor_email=current_user.email if current_user else "citizen-portal",
            actor_role=current_user.role if current_user else "citizen",
            action_type="SUBMITTED",
            new_value="Submitted",
            note=f"AI Triage ({triage.model_mode}): Routed to {triage.department} ({int(triage.department_confidence * 100)}%) | Urgency: {triage.urgency}",
        )
    )
    db.add(
        Notification(
            petition_id=pid,
            recipient_contact=petition.citizen_contact,
            channel="in_app",
            message=f"Petition {pid} received and provisionally routed to {triage.department} ({triage.urgency} priority).",
        )
    )
    db.commit()
    db.refresh(petition)
    return _serialize_citizen(petition)


@router.get("/{petition_id}", response_model=PetitionCitizenTrackOut)
def track_petition(petition_id: str, db: Session = Depends(get_db)):
    petition = db.query(Petition).filter(Petition.petition_id == petition_id.strip().upper()).first()
    if not petition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Petition '{petition_id}' not found")
    return _serialize_citizen(petition)


@router.get("", response_model=PetitionListResponse)
def list_petitions(
    department: Optional[str] = Query(default=None),
    urgency: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    needs_review: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=15, ge=1, le=100),
    db: Session = Depends(get_db),
    _clerk: User = Depends(require_clerk),
):
    q = db.query(Petition)
    if department and department != "All":
        q = q.filter(Petition.assigned_department == department)
    if urgency and urgency != "All":
        q = q.filter(Petition.final_urgency == urgency)
    if status_filter and status_filter != "All":
        q = q.filter(Petition.status == status_filter)
    if needs_review is not None:
        q = q.filter(Petition.needs_human_review == needs_review)
    if search and search.strip():
        term = f"%{search.strip()}%"
        q = q.filter(
            or_(
                Petition.petition_id.ilike(term),
                Petition.summary.ilike(term),
                Petition.original_text.ilike(term),
                Petition.location.ilike(term),
            )
        )

    total = q.count()
    total_pages = max(1, math.ceil(total / page_size))
    rows = q.order_by(Petition.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    items = [
        PetitionListItemOut(
            petition_id=r.petition_id,
            summary=r.summary,
            location=r.location,
            detected_language=r.detected_language,
            language_name=r.language_name,
            predicted_department=r.predicted_department,
            department_confidence=r.department_confidence,
            assigned_department=r.assigned_department,
            predicted_urgency=r.predicted_urgency,
            final_urgency=r.final_urgency,
            status=r.status,
            needs_human_review=r.needs_human_review,
            duplicate_count=len(json.loads(r.duplicates_json or "[]")),
            assigned_officer=r.assigned_officer,
            created_at=r.created_at,
        )
        for r in rows
    ]
    return PetitionListResponse(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)


@router.get("/{petition_id}/detail", response_model=PetitionDetailOut)
def get_petition_detail(
    petition_id: str,
    db: Session = Depends(get_db),
    _clerk: User = Depends(require_clerk),
):
    petition = db.query(Petition).filter(Petition.petition_id == petition_id.strip().upper()).first()
    if not petition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Petition '{petition_id}' not found")
    return _serialize_detail(petition)


@router.patch("/{petition_id}/triage", response_model=PetitionDetailOut)
def update_triage(
    petition_id: str,
    payload: TriageUpdate,
    db: Session = Depends(get_db),
    clerk: User = Depends(require_clerk),
):
    petition = db.query(Petition).filter(Petition.petition_id == petition_id.strip().upper()).first()
    if not petition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Petition '{petition_id}' not found")

    changes: list[str] = []
    if payload.assigned_department and payload.assigned_department != petition.assigned_department:
        db.add(
            ActionHistory(
                petition_id=petition.petition_id,
                actor_email=clerk.email,
                actor_role=clerk.role,
                action_type="DEPARTMENT_OVERRIDE",
                old_value=petition.assigned_department,
                new_value=payload.assigned_department,
                note=payload.note,
            )
        )
        petition.assigned_department = payload.assigned_department
        changes.append(f"Department -> {payload.assigned_department}")

    if payload.final_urgency and payload.final_urgency != petition.final_urgency:
        db.add(
            ActionHistory(
                petition_id=petition.petition_id,
                actor_email=clerk.email,
                actor_role=clerk.role,
                action_type="URGENCY_OVERRIDE",
                old_value=petition.final_urgency,
                new_value=payload.final_urgency,
                note=payload.note,
            )
        )
        petition.final_urgency = payload.final_urgency
        changes.append(f"Urgency -> {payload.final_urgency}")

    if payload.assigned_officer is not None and payload.assigned_officer != petition.assigned_officer:
        db.add(
            ActionHistory(
                petition_id=petition.petition_id,
                actor_email=clerk.email,
                actor_role=clerk.role,
                action_type="OFFICER_ASSIGNED",
                old_value=petition.assigned_officer,
                new_value=payload.assigned_officer,
                note=payload.note,
            )
        )
        petition.assigned_officer = payload.assigned_officer
        if petition.status == "Submitted":
            petition.status = "Assigned"
        changes.append(f"Officer -> {payload.assigned_officer}")

    if payload.duplicate_of_id is not None:
        petition.duplicate_of_id = payload.duplicate_of_id or None

    if payload.mark_reviewed:
        petition.needs_human_review = False

    if not changes and payload.note:
        db.add(
            ActionHistory(
                petition_id=petition.petition_id,
                actor_email=clerk.email,
                actor_role=clerk.role,
                action_type="CLERK_REVIEWED",
                new_value=petition.assigned_department,
                note=payload.note,
            )
        )

    if changes:
        db.add(
            Notification(
                petition_id=petition.petition_id,
                recipient_contact=petition.citizen_contact,
                channel="in_app",
                message=f"Your petition {petition.petition_id} was reviewed by {clerk.full_name}: {', '.join(changes)}.",
            )
        )

    db.commit()
    db.refresh(petition)
    return _serialize_detail(petition)


@router.patch("/{petition_id}/status", response_model=PetitionDetailOut)
def update_status(
    petition_id: str,
    payload: StatusUpdate,
    db: Session = Depends(get_db),
    clerk: User = Depends(require_clerk),
):
    petition = db.query(Petition).filter(Petition.petition_id == petition_id.strip().upper()).first()
    if not petition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Petition '{petition_id}' not found")

    old_status = petition.status
    petition.status = payload.status
    if payload.status in {"Assigned", "In Progress", "Resolved", "Rejected"}:
        petition.needs_human_review = False

    db.add(
        ActionHistory(
            petition_id=petition.petition_id,
            actor_email=clerk.email,
            actor_role=clerk.role,
            action_type="STATUS_UPDATED",
            old_value=old_status,
            new_value=payload.status,
            note=payload.note,
        )
    )
    db.add(
        Notification(
            petition_id=petition.petition_id,
            recipient_contact=petition.citizen_contact,
            channel="in_app",
            message=f"Status of petition {petition.petition_id} updated from {old_status} to {payload.status}."
            + (f" Remark: {payload.note}" if payload.note else ""),
        )
    )
    db.commit()
    db.refresh(petition)
    return _serialize_detail(petition)
