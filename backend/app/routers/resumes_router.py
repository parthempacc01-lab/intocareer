import os
import uuid
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Resume, User
from app.schemas import ResumeOut
from app.services.nlp_engine import extract_skills, extract_text_from_docx, extract_text_from_pdf

router = APIRouter(prefix="/api/resumes", tags=["resumes"])

MAX_RESUME_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
STORAGE_ROOT = Path(os.getenv("RESUME_STORAGE_DIR", "storage/resumes"))


@router.get("", response_model=List[ResumeOut])
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )


@router.post("/upload", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    title: str = Form(...),
    version_label: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_name = Path(file.filename or "resume.pdf").name
    ext = Path(raw_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF, DOCX, TXT, or MD resumes are supported")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    if len(content) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume exceeds 5 MB size limit")

    if ext == ".pdf":
        raw_text = extract_text_from_pdf(content)
    elif ext == ".docx":
        raw_text = extract_text_from_docx(content)
    else:
        raw_text = content.decode("utf-8", errors="ignore").strip()

    if version_label.strip():
        title = f"{title.strip()} ({version_label.strip()})"

    if not raw_text:
        raise HTTPException(status_code=400, detail="Could not extract text from uploaded file")

    user_dir = STORAGE_ROOT / str(current_user.id)
    user_dir.mkdir(parents=True, exist_ok=True)
    storage_key = f"{current_user.id}/{uuid.uuid4().hex}_{raw_name}"
    (STORAGE_ROOT / storage_key).write_bytes(content)

    skills = extract_skills(raw_text)
    resume = Resume(
        user_id=current_user.id,
        title=title.strip(),
        filename=raw_name,
        storage_key=storage_key,
        file_size_bytes=len(content),
        raw_text=raw_text,
        extracted_skills=skills,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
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

    if resume.storage_key:
        file_path = STORAGE_ROOT / resume.storage_key
        if file_path.exists():
            file_path.unlink(missing_ok=True)

    db.delete(resume)
    db.commit()
    return None


@router.post("/{resume_id}/ats-check")
def ats_keyword_check(
    resume_id: int,
    job_description: str = Form(...),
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

    resume_skills = {s.lower() for s in extract_skills(resume.raw_text)}
    jd_skills = {s.lower() for s in extract_skills(job_description)}
    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)
    coverage = round((len(matched) / len(jd_skills)) * 100, 1) if jd_skills else 100.0
    word_count = len(resume.raw_text.split())

    return {
        "resume_id": resume.id,
        "ats_score": coverage,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "word_count": word_count,
        "recommendations": [
            f"Add missing keywords where truthful: {', '.join(missing[:6])}" if missing else "Strong keyword coverage.",
            "Keep resume length between 400 and 900 words for optimal ATS parsing." if word_count < 300 or word_count > 1000 else "Word count is within optimal ATS range.",
        ],
    }


@router.post("/{resume_id}/tailor")
def tailor_resume(
    resume_id: int,
    job_title: str = Form(...),
    company: str = Form(...),
    job_description: str = Form(...),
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

    resume_skills = {s.lower() for s in extract_skills(resume.raw_text)}
    jd_skills = {s.lower() for s in extract_skills(job_description)}
    missing = sorted(jd_skills - resume_skills)
    matched = sorted(resume_skills & jd_skills)

    return {
        "resume_id": resume.id,
        "target_role": f"{job_title} at {company}",
        "priority_skills_to_highlight": matched[:8],
        "skills_to_add_if_applicable": missing[:8],
        "suggested_summary": (
            f"Results-driven candidate targeting {job_title} at {company}, bringing hands-on experience in "
            f"{', '.join(matched[:5]) or 'software engineering and problem solving'}."
        ),
    }


@router.post("/{resume_id}/cover-letter")
def generate_cover_letter(
    resume_id: int,
    job_title: str = Form(...),
    company: str = Form(...),
    job_description: str = Form(""),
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

    skills = extract_skills(resume.raw_text)[:6]
    skill_phrase = ", ".join(skills) if skills else "full-stack development and analytical problem solving"
    letter = (
        f"Dear {company} Hiring Team,\n\n"
        f"I am excited to apply for the {job_title} role at {company}. "
        f"My background includes hands-on experience with {skill_phrase}, which aligns closely with your team's needs.\n\n"
        f"I would welcome the opportunity to discuss how my skills and project experience can contribute to {company}.\n\n"
        f"Sincerely,\n{current_user.full_name}"
    )
    return {"resume_id": resume.id, "company": company, "job_title": job_title, "cover_letter": letter}


@router.get("/{resume_id}/export")
def export_resume(
    resume_id: int,
    format: str = "txt",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from fastapi.responses import PlainTextResponse

    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    ext = "md" if format.lower() == "md" else "txt"
    filename = f"{resume.title.replace(' ', '_')}.{ext}"
    return PlainTextResponse(
        content=resume.raw_text,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
