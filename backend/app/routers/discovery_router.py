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
    limit: int = Query(10, ge=1, le=25),
    user: User = Depends(get_current_user),
):
    return search_public_jobs(query=q, limit=limit)


@router.get("/postings", response_model=List[JobPostingOut])
def list_saved_postings(
    work_mode: Optional[str] = None,
    employment_type: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = db.query(JobPosting).filter(JobPosting.user_id == user.id)
    if work_mode:
        q = q.filter(JobPosting.work_mode == work_mode)
    if employment_type:
        q = q.filter(JobPosting.employment_type == employment_type)
    return q.order_by(JobPosting.retrieved_at.desc()).all()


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
