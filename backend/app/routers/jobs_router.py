from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import ApplicationEvent, JobApplication, User
from app.schemas import ApplicationEventOut, JobCreate, JobOut, JobUpdate, PaginatedJobsOut

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/export/csv")
def export_jobs_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    import csv
    import io
    from fastapi.responses import StreamingResponse

    jobs = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .order_by(JobApplication.created_at.desc())
        .all()
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "ID", "Company", "Role", "Status", "Location", "Employment Type",
        "Salary Range", "Job URL", "Applied Date", "Deadline",
        "Follow-up Date", "Interview Date", "Recruiter Name", "Recruiter Email",
        "Rejection Reason", "Notes",
    ])
    for j in jobs:
        writer.writerow([
            j.id, j.company, j.role, j.status, j.location, j.employment_type,
            j.salary_range, j.job_url,
            j.applied_date.isoformat() if j.applied_date else "",
            j.deadline.isoformat() if j.deadline else "",
            j.follow_up_date.isoformat() if j.follow_up_date else "",
            j.interview_date.isoformat() if j.interview_date else "",
            j.recruiter_name, j.recruiter_email, j.rejection_reason, j.notes,
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="applications.csv"'},
    )


@router.post("/check-duplicate")
def check_duplicate_job(
    company: str = Query(...),
    role: str = Query(...),
    job_url: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(JobApplication).filter(JobApplication.user_id == current_user.id)
    matches = q.filter(
        JobApplication.company.ilike(company.strip()),
        JobApplication.role.ilike(role.strip()),
    ).all()
    url_match = None
    if job_url and job_url.strip():
        url_match = q.filter(JobApplication.job_url == job_url.strip()).first()
    return {
        "is_duplicate": bool(matches or url_match),
        "matching_ids": list({m.id for m in matches} | ({url_match.id} if url_match else set())),
    }


@router.get("", response_model=PaginatedJobsOut)
def list_jobs(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    employment_type: Optional[str] = Query(None),
    sort_by: str = Query("position", pattern="^(position|newest|deadline)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(JobApplication).filter(JobApplication.user_id == current_user.id)

    if status_filter:
        query = query.filter(JobApplication.status == status_filter)
    if location:
        query = query.filter(JobApplication.location.ilike(f"%{location}%"))
    if employment_type:
        query = query.filter(JobApplication.employment_type == employment_type)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(JobApplication.company.ilike(term), JobApplication.role.ilike(term))
        )

    total = query.count()

    if sort_by == "newest":
        query = query.order_by(JobApplication.created_at.desc())
    elif sort_by == "deadline":
        query = query.order_by(JobApplication.deadline.asc().nullslast(), JobApplication.created_at.desc())
    else:
        query = query.order_by(JobApplication.position.asc(), JobApplication.updated_at.desc())

    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return PaginatedJobsOut(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=JobOut, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = JobApplication(user_id=current_user.id, **payload.model_dump())
    db.add(job)
    db.flush()

    event = ApplicationEvent(
        user_id=current_user.id,
        job_id=job.id,
        event_type="created",
        to_status=job.status,
        summary=f"Added {job.role} at {job.company} ({job.status})",
    )
    db.add(event)
    db.commit()
    db.refresh(job)
    return job


@router.get("/{job_id}", response_model=JobOut)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobApplication)
        .filter(JobApplication.id == job_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job application not found")
    return job


@router.patch("/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    payload: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobApplication)
        .filter(JobApplication.id == job_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job application not found")

    old_status = job.status
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(job, field, value)

    if "status" in updates and updates["status"] != old_status:
        event = ApplicationEvent(
            user_id=current_user.id,
            job_id=job.id,
            event_type="status_change",
            from_status=old_status,
            to_status=job.status,
            summary=f"Moved from {old_status} to {job.status}",
        )
        db.add(event)

    db.commit()
    db.refresh(job)
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobApplication)
        .filter(JobApplication.id == job_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job application not found")

    db.delete(job)
    db.commit()
    return None


@router.get("/{job_id}/events", response_model=List[ApplicationEventOut])
def list_job_events(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobApplication)
        .filter(JobApplication.id == job_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job application not found")

    return (
        db.query(ApplicationEvent)
        .filter(ApplicationEvent.job_id == job_id, ApplicationEvent.user_id == current_user.id)
        .order_by(ApplicationEvent.created_at.desc())
        .all()
    )


@router.post("/{job_id}/prepare")
def prepare_application(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.models import CareerProfile, Resume
    from app.services.application_prep import prepare_application_materials

    job = db.query(JobApplication).filter(JobApplication.id == job_id, JobApplication.user_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job application not found")
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == current_user.id).first()
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return prepare_application_materials(job, profile, resumes)
