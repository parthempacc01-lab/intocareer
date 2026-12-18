from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.discovery_schemas import JobPostingCreate, JobPostingOut
from app.models import ApplicationEvent, Company, JobApplication, JobPosting, User
from app.services.job_intelligence import extract_job_intelligence, search_public_jobs

router = APIRouter(prefix="/api/discover", tags=["Job Discovery"])


@router.get("/search")
def search_jobs(
    q: str = Query("", description="Search query"),
    location: str = Query("", description="Location filter"),
    limit: int = Query(10, ge=1, le=25),
    user: User = Depends(get_current_user),
):
    results = search_public_jobs(query=q, limit=limit)
    if location.strip():
        loc = location.strip().lower()
        results = [
            r for r in results
            if loc in str(r.get("location", "")).lower() or loc in str(r.get("work_mode", "")).lower()
        ]
    return results


@router.post("/import-link")
def import_job_link(
    url: str = Query(..., description="Job posting URL to import"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    normalized_url = url.strip()
    if not normalized_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")

    existing_posting = (
        db.query(JobPosting)
        .filter(JobPosting.user_id == user.id, JobPosting.application_url == normalized_url)
        .first()
    )
    existing_app = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == user.id, JobApplication.job_url == normalized_url)
        .first()
    )
    from urllib.parse import urlparse

    parsed = urlparse(normalized_url)
    domain = parsed.netloc.replace("www.", "")
    slug_parts = [p for p in parsed.path.split("/") if p]
    inferred_title = slug_parts[-1].replace("-", " ").title() if slug_parts else "Imported Role"
    inferred_company = domain.split(".")[0].title() if domain else "Unknown Company"

    return {
        "source_url": normalized_url,
        "inferred_company": inferred_company,
        "inferred_title": inferred_title,
        "is_duplicate": bool(existing_posting or existing_app),
        "duplicate_posting_id": existing_posting.id if existing_posting else None,
        "duplicate_application_id": existing_app.id if existing_app else None,
    }


@router.get("/postings", response_model=List[JobPostingOut])
def list_saved_postings(
    role: Optional[str] = None,
    company: Optional[str] = None,
    location: Optional[str] = None,
    skills: Optional[str] = None,
    work_mode: Optional[str] = None,
    employment_type: Optional[str] = None,
    source: Optional[str] = None,
    is_saved: Optional[bool] = None,
    deadline_before: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(JobPosting).filter(JobPosting.user_id == user.id)
    if role:
        q = q.filter(JobPosting.title.ilike(f"%{role.strip()}%"))
    if company:
        q = q.filter(JobPosting.company_name.ilike(f"%{company.strip()}%"))
    if location:
        q = q.filter(JobPosting.location.ilike(f"%{location.strip()}%"))
    if work_mode:
        q = q.filter(JobPosting.work_mode == work_mode)
    if employment_type:
        q = q.filter(JobPosting.employment_type == employment_type)
    if source:
        q = q.filter(JobPosting.source_name.ilike(f"%{source.strip()}%"))
    if is_saved is not None:
        q = q.filter(JobPosting.is_saved == is_saved)
    if deadline_before:
        from datetime import datetime
        try:
            dt = datetime.fromisoformat(deadline_before.replace("Z", "+00:00"))
            q = q.filter(JobPosting.deadline != None, JobPosting.deadline <= dt)  # noqa: E711
        except ValueError:
            pass
    results = q.order_by(JobPosting.retrieved_at.desc()).all()
    if skills:
        wanted = [s.strip().lower() for s in skills.split(",") if s.strip()]
        if wanted:
            results = [
                p for p in results
                if any(
                    w in [sk.lower() for sk in (p.required_skills or []) + (p.preferred_skills or [])]
                    for w in wanted
                )
            ]
    return results


@router.patch("/postings/{posting_id}/bookmark", response_model=JobPostingOut)
def toggle_bookmark_posting(
    posting_id: int,
    is_saved: bool = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    posting = (
        db.query(JobPosting)
        .filter(JobPosting.id == posting_id, JobPosting.user_id == user.id)
        .first()
    )
    if not posting:
        raise HTTPException(status_code=404, detail="Job posting not found")
    posting.is_saved = is_saved
    db.commit()
    db.refresh(posting)
    return posting


@router.post("/postings", response_model=JobPostingOut, status_code=status.HTTP_201_CREATED)
def save_or_parse_posting(
    payload: JobPostingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    intel = extract_job_intelligence(payload.description, payload.title)
    company = db.query(Company).filter(Company.name == payload.company_name).first()
    if not company:
        company = Company(name=payload.company_name)
        db.add(company)
        db.flush()

    posting = JobPosting(
        user_id=user.id,
        company_id=company.id,
        company_name=payload.company_name,
        title=payload.title,
        location=payload.location,
        work_mode=payload.work_mode or intel["work_mode"],
        employment_type=payload.employment_type or intel["employment_type"],
        experience_level=intel["experience_level"],
        education_requirements=intel["education_requirements"],
        salary_info=payload.salary_info,
        description=payload.description,
        required_skills=intel["required_skills"],
        preferred_skills=intel["preferred_skills"],
        application_url=payload.application_url,
        source_name=payload.source_name,
        posted_at=payload.posted_at,
    )
    db.add(posting)
    db.commit()
    db.refresh(posting)
    return posting


@router.post("/postings/{posting_id}/import", status_code=status.HTTP_201_CREATED)
def import_to_tracker(
    posting_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    posting = db.query(JobPosting).filter(JobPosting.id == posting_id, JobPosting.user_id == user.id).first()
    if not posting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found")

    job = JobApplication(
        user_id=user.id,
        company=posting.company_name,
        role=posting.title,
        location=posting.location,
        job_url=posting.application_url,
        description=posting.description,
        status="Saved",
    )
    db.add(job)
    db.flush()
    db.add(
        ApplicationEvent(
            job_id=job.id,
            user_id=user.id,
            event_type="created",
            to_status="Saved",
            summary=f"Imported from Job Discovery ({posting.source_name})",
        )
    )
    db.commit()
    db.refresh(job)
    return {"job_id": job.id, "status": job.status}


@router.delete("/postings/{posting_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_posting(posting_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    posting = db.query(JobPosting).filter(JobPosting.id == posting_id, JobPosting.user_id == user.id).first()
    if not posting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found")
    db.delete(posting)
    db.commit()
