from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import JobApplication, MatchAnalysis, Resume, User
from app.schemas import MatchOut, MatchRequest
from app.services.nlp_engine import analyze_match

router = APIRouter(prefix="/api/match", tags=["matching"])


@router.get("", response_model=List[MatchOut])
def list_matches(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(MatchAnalysis)
        .filter(MatchAnalysis.user_id == current_user.id)
        .order_by(MatchAnalysis.created_at.desc())
        .all()
    )


@router.post("", response_model=MatchOut, status_code=status.HTTP_201_CREATED)
def run_match(
    payload: MatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    jd_text = payload.job_description or ""
    if payload.job_id is not None:
        job = (
            db.query(JobApplication)
            .filter(JobApplication.id == payload.job_id, JobApplication.user_id == current_user.id)
            .first()
        )
        if not job:
            raise HTTPException(status_code=404, detail="Job application not found")
        if not jd_text:
            jd_text = f"{job.role} at {job.company}\n{job.description}"

    if not jd_text.strip():
        raise HTTPException(status_code=400, detail="Provide job_description or a job_id with description")

    result = analyze_match(resume.raw_text, jd_text)
    record = MatchAnalysis(
        user_id=current_user.id,
        resume_id=resume.id,
        job_id=payload.job_id,
        job_description=jd_text,
        **result,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.post("/compare")
def compare_jobs(
    resume_id: int,
    job_ids: List[int],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    jobs = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id, JobApplication.id.in_(job_ids))
        .all()
    )
    comparisons = []
    for job in jobs:
        jd = job.notes or f"{job.role} at {job.company}"
        res = analyze_match(resume.raw_text, jd)
        comparisons.append({
            "job_id": job.id,
            "company": job.company,
            "role": job.role,
            "overall_score": res.get("overall_score", 0),
            "matched_skills": res.get("matched_skills", []),
            "missing_skills": res.get("missing_skills", []),
            "explanation": f"Matched {len(res.get('matched_skills', []))} skills; missing {len(res.get('missing_skills', []))} skills.",
        })
    comparisons.sort(key=lambda x: x["overall_score"], reverse=True)
    return {
        "resume_id": resume.id,
        "disclaimer": "This score is an estimate based on the information provided. It is not an employer decision and does not guarantee an interview or offer.",
        "comparisons": comparisons,
    }
