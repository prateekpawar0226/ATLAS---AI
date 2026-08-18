"""Technical Security Posture Score evaluation and control metrics engine."""

from typing import Dict, Any, List
from collections import defaultdict
from sqlalchemy.orm import Session
from app.models.security import SecurityControl, SecurityIncident, SecurityReview
from app.security.controls.registry import seed_default_security_controls


SEVERITY_WEIGHTS = {
    "CRITICAL": 4.0,
    "HIGH": 3.0,
    "MEDIUM": 2.0,
    "LOW": 1.0,
}


def calculate_security_posture(db: Session) -> Dict[str, Any]:
    """Calculates deterministic Technical Security Posture Score (0-100) and control coverage."""
    # Ensure baseline controls are seeded
    seed_default_security_controls(db)

    controls: List[SecurityControl] = db.query(SecurityControl).all()
    incidents: List[SecurityIncident] = db.query(SecurityIncident).filter(
        SecurityIncident.status.in_(["DETECTED", "TRIAGED", "CONTAINED"])
    ).all()
    reviews: List[SecurityReview] = db.query(SecurityReview).filter(
        SecurityReview.status.in_(["OPEN", "IN_REVIEW"])
    ).all()

    total_controls = len(controls)
    status_counts = defaultdict(int)
    category_counts = defaultdict(lambda: {"total": 0, "implemented": 0})

    max_weighted_score = 0.0
    achieved_weighted_score = 0.0

    for c in controls:
        weight = SEVERITY_WEIGHTS.get(c.severity_if_missing, 2.0)
        max_weighted_score += weight
        status_counts[c.implementation_status] += 1
        category_counts[c.category]["total"] += 1

        if c.implementation_status == "IMPLEMENTED":
            achieved_weighted_score += weight
            category_counts[c.category]["implemented"] += 1
        elif c.implementation_status == "PARTIALLY_IMPLEMENTED":
            achieved_weighted_score += weight * 0.5

    # Base score percentage
    base_score = (achieved_weighted_score / max_weighted_score * 100.0) if max_weighted_score > 0 else 0.0

    # Deductions for active open incidents and reviews
    critical_findings = sum(1 for r in reviews if r.severity == "CRITICAL") + sum(1 for i in incidents if i.severity == "CRITICAL")
    high_findings = sum(1 for r in reviews if r.severity == "HIGH") + sum(1 for i in incidents if i.severity == "HIGH")
    medium_findings = sum(1 for r in reviews if r.severity == "MEDIUM") + sum(1 for i in incidents if i.severity == "MEDIUM")

    deductions = (critical_findings * 10.0) + (high_findings * 4.0) + (medium_findings * 1.5)
    final_score = max(0.0, min(100.0, round(base_score - deductions, 1)))

    category_summary = {}
    for cat, val in category_counts.items():
        cov_pct = round((val["implemented"] / val["total"] * 100.0), 1) if val["total"] > 0 else 0.0
        category_summary[cat] = {
            "total": val["total"],
            "implemented": val["implemented"],
            "coverage_percent": cov_pct,
        }

    return {
        "title": "ATLAS Technical Security Posture Score",
        "posture_score": final_score,
        "max_score": 100.0,
        "controls_summary": {
            "total": total_controls,
            "implemented": status_counts["IMPLEMENTED"],
            "partially_implemented": status_counts["PARTIALLY_IMPLEMENTED"],
            "not_implemented": status_counts["NOT_IMPLEMENTED"],
            "external_process_required": status_counts["EXTERNAL_PROCESS_REQUIRED"],
            "implementation_rate_percent": round((status_counts["IMPLEMENTED"] / total_controls * 100.0), 1) if total_controls > 0 else 0.0,
        },
        "findings_summary": {
            "critical": critical_findings,
            "high": high_findings,
            "medium": medium_findings,
            "total_open_findings": critical_findings + high_findings + medium_findings,
        },
        "active_incidents_count": len(incidents),
        "category_breakdown": category_summary,
        "notice": "Technical controls assessment only. Does NOT constitute formal regulatory or third-party audit certification.",
    }
