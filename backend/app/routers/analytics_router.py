from __future__ import annotations

from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.auth import require_clerk
from backend.app.database import get_db
from backend.app.models.db_models import Petition, User

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/overview")
def get_analytics_overview(
    db: Session = Depends(get_db),
    _clerk: User = Depends(require_clerk),
):
    petitions = db.query(Petition).all()
    total = len(petitions)
    pending_review = sum(1 for p in petitions if p.needs_human_review)
    critical = sum(1 for p in petitions if p.final_urgency == "Critical" and p.status != "Resolved")
    resolved = sum(1 for p in petitions if p.status == "Resolved")
    in_progress = sum(1 for p in petitions if p.status in {"Under Review", "Assigned", "In Progress"})

    dept_counts = Counter(p.assigned_department for p in petitions)
    urgency_counts = Counter(p.final_urgency for p in petitions)
    status_counts = Counter(p.status for p in petitions)
    lang_counts = Counter(p.language_name for p in petitions)

    # AI agreement rate (how often clerk kept AI's predicted department)
    overrides = sum(1 for p in petitions if p.assigned_department != p.predicted_department)
    ai_agreement_rate = round(((total - overrides) / total) * 100, 1) if total > 0 else 100.0

    # Daily trend from created_at
    daily = Counter(p.created_at.strftime("%Y-%m-%d") for p in petitions if p.created_at)
    trends = [{"date": d, "count": daily[d]} for d in sorted(daily.keys())[-14:]]

    # Geographic hotspots aggregated by ward/location (only where lat/lng exist)
    hotspot_groups: dict[str, dict] = {}
    for p in petitions:
        if p.lat is not None and p.lng is not None:
            key = p.ward or p.location.split(",")[0].strip()
            if key not in hotspot_groups:
                hotspot_groups[key] = {
                    "area": key,
                    "location": p.location,
                    "lat": p.lat,
                    "lng": p.lng,
                    "count": 0,
                    "critical_count": 0,
                    "top_department": p.assigned_department,
                    "depts": Counter(),
                }
            hotspot_groups[key]["count"] += 1
            if p.final_urgency == "Critical":
                hotspot_groups[key]["critical_count"] += 1
            hotspot_groups[key]["depts"][p.assigned_department] += 1

    hotspots = []
    for g in hotspot_groups.values():
        top_dept = g["depts"].most_common(1)[0][0]
        hotspots.append(
            {
                "area": g["area"],
                "location": g["location"],
                "lat": g["lat"],
                "lng": g["lng"],
                "count": g["count"],
                "critical_count": g["critical_count"],
                "top_department": top_dept,
            }
        )
    hotspots.sort(key=lambda h: h["count"], reverse=True)

    return {
        "kpis": {
            "total": total,
            "pending_review": pending_review,
            "critical_active": critical,
            "in_progress": in_progress,
            "resolved": resolved,
            "ai_agreement_rate": ai_agreement_rate,
        },
        "department_distribution": [
            {"name": dept, "count": dept_counts.get(dept, 0)}
            for dept in ["Water", "Roads", "Electricity", "Sanitation", "Health", "Police"]
        ],
        "urgency_distribution": [
            {"name": urg, "count": urgency_counts.get(urg, 0)}
            for urg in ["Critical", "High", "Medium", "Low"]
        ],
        "status_distribution": [
            {"name": st, "count": status_counts.get(st, 0)}
            for st in ["Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected"]
        ],
        "language_distribution": [{"name": k, "count": v} for k, v in lang_counts.most_common()],
        "trends": trends,
        "hotspots": hotspots,
    }
