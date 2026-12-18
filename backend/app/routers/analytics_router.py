from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import ApplicationEvent, JobApplication, MatchAnalysis, User

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/dashboard")
def get_dashboard_analytics(
    days: int = Query(90, ge=7, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    jobs = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id, JobApplication.created_at >= cutoff)
        .all()
    )
    events = (
        db.query(ApplicationEvent)
        .filter(ApplicationEvent.user_id == current_user.id, ApplicationEvent.created_at >= cutoff)
        .all()
    )
    matches = db.query(MatchAnalysis).filter(MatchAnalysis.user_id == current_user.id).all()

    total_applications = len(jobs)
    status_counts = Counter(job.status for job in jobs)

    # Distinct job_ids that reached Interview/Offer/Response via ApplicationEvent or current status
    interview_job_ids = {j.id for j in jobs if j.status in ("Interview", "Offer")} | {
        e.job_id for e in events if e.to_status in ("Interview", "Offer")
    }
    offer_job_ids = {j.id for j in jobs if j.status == "Offer"} | {
        e.job_id for e in events if e.to_status == "Offer"
    }
    responded_job_ids = {j.id for j in jobs if j.status in ("OA", "Interview", "Offer", "Rejected")} | {
        e.job_id for e in events if e.to_status in ("OA", "Interview", "Offer", "Rejected")
    }

    interview_conversion_rate = (
        round((len(interview_job_ids) / total_applications) * 100, 1) if total_applications else 0.0
    )
    success_rate = round((len(offer_job_ids) / total_applications) * 100, 1) if total_applications else 0.0
    response_rate = round((len(responded_job_ids) / total_applications) * 100, 1) if total_applications else 0.0

    missing_counter: Counter = Counter()
    for m in matches:
        for skill in m.missing_skills or []:
            missing_counter[skill] += 1

    weekly_map = defaultdict(int)
    for ev in events:
        if ev.created_at and ev.event_type == "created":
            weekly_map[ev.created_at.strftime("%Y-W%W")] += 1
    if not weekly_map:
        for job in jobs:
            if job.created_at:
                weekly_map[job.created_at.strftime("%Y-W%W")] += 1

    return {
        "date_range_days": days,
        "total_applications": total_applications,
        "interviews_scheduled": len(interview_job_ids),
        "offers_received": len(offer_job_ids),
        "response_rate": response_rate,
        "status_breakdown": dict(status_counts),
        "interview_conversion_rate": interview_conversion_rate,
        "application_success_rate": success_rate,
        "top_missing_skills": [
            {"skill": skill, "count": count}
            for skill, count in missing_counter.most_common(8)
        ],
        "weekly_activity": [
            {"week": week, "applications": count}
            for week, count in sorted(weekly_map.items())
        ],
    }


@router.get("/career-health")
def get_career_health(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    from app.services.career_health import compute_career_health

    return compute_career_health(db, user)
