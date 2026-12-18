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
from app.services.nlp_engine import extract_skills, extract_text_from_pdf

router = APIRouter(prefix="/api/resumes", tags=["resumes"])

MAX_RESUME_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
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
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_name = Path(file.filename or "resume.pdf").name
    ext = Path(raw_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF, TXT, or MD resumes are supported")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    if len(content) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume exceeds 5 MB size limit")

    if ext == ".pdf":
        raw_text = extract_text_from_pdf(content)
    else:
        raw_text = content.decode("utf-8", errors="ignore").strip()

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
