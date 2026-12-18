import os
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import (
    CompanyResearch,
    JobApplication,
    JobPosting,
    Notification,
    Reminder,
    Resume,
    SavedSearch,
    User,
)

router = APIRouter(prefix="/api/phase3", tags=["Automation & Privacy"])


class SavedSearchIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    role: str = ""
    location: str = ""
    skills: List[str] = Field(default_factory=list)
    work_mode: str = ""
    employment_type: str = ""
    email_alerts_enabled: bool = False


class SavedSearchOut(SavedSearchIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class CompanyResearchIn(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=255)
    website: str = ""
    industry: str = ""
    location: str = ""
    hiring_notes: str = ""
    recruiter_notes: str = ""
    interview_experience_notes: str = ""
    prep_resources: List[str] = Field(default_factory=list)
    useful_links: List[str] = Field(default_factory=list)


class CompanyResearchOut(CompanyResearchIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class AccountDeleteConfirm(BaseModel):
    confirmation: str = Field(..., description="Must be 'DELETE'")


# --- Saved Searches & Alerts ---
@router.get("/saved-searches", response_model=List[SavedSearchOut])
def list_saved_searches(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(SavedSearch).filter(SavedSearch.user_id == user.id).all()


@router.post("/saved-searches", response_model=SavedSearchOut, status_code=status.HTTP_201_CREATED)
def create_saved_search(payload: SavedSearchIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = SavedSearch(user_id=user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/saved-searches/{search_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_saved_search(search_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.query(SavedSearch).filter(SavedSearch.id == search_id, SavedSearch.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Saved search not found")
    db.delete(item)
    db.commit()


@router.post("/saved-searches/match")
def run_saved_search_alerts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    searches = db.query(SavedSearch).filter(SavedSearch.user_id == user.id).all()
    postings = db.query(JobPosting).filter(JobPosting.user_id == user.id).all()
    created_notifications = 0

    for s in searches:
        for p in postings:
            if s.role and s.role.lower() not in (p.title or "").lower():
                continue
            if s.location and s.location.lower() not in (p.location or "").lower():
                continue
            if s.work_mode and s.work_mode.lower() != (p.work_mode or "").lower():
                continue
            if s.employment_type and s.employment_type.lower() != (p.employment_type or "").lower():
                continue
            notif = Notification(
                user_id=user.id,
                title=f"Saved Search Match: {s.name}",
                message=f"{p.title} at {p.company_name} matches your saved search '{s.name}'.",
            )
            db.add(notif)
            created_notifications += 1

    db.commit()
    return {
        "matches_found": created_notifications,
        "email_delivery_configured": bool(settings.SMTP_HOST and settings.SMTP_USER),
    }


# --- Calendar (.ics & optional Google Calendar status) ---
@router.get("/calendar/ics")
def export_calendar_ics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    reminders = db.query(Reminder).filter(Reminder.user_id == user.id).all()
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//IntoCareer//ApplyOS//EN",
    ]
    for r in reminders:
        dt_str = r.due_at.strftime("%Y%m%dT%H%M%SZ") if r.due_at else "20261231T120000Z"
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:reminder-{r.id}@intocareer",
            f"DTSTART:{dt_str}",
            f"SUMMARY:{r.title}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return PlainTextResponse(
        content="\r\n".join(lines),
        media_type="text/calendar",
        headers={"Content-Disposition": 'attachment; filename="intocareer_events.ics"'},
    )


@router.get("/calendar/google-status")
def google_calendar_status():
    return {
        "configured": bool(os.getenv("GOOGLE_CLIENT_ID") and os.getenv("GOOGLE_CLIENT_SECRET")),
        "mode": "optional_env_only",
    }


# --- Company Research Workspace ---
@router.get("/company-research", response_model=List[CompanyResearchOut])
def list_company_research(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(CompanyResearch).filter(CompanyResearch.user_id == user.id).all()


@router.post("/company-research", response_model=CompanyResearchOut, status_code=status.HTTP_201_CREATED)
def create_company_research(payload: CompanyResearchIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = CompanyResearch(user_id=user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/company-research/{research_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_company_research(research_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.query(CompanyResearch).filter(CompanyResearch.id == research_id, CompanyResearch.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Company research not found")
    db.delete(item)
    db.commit()


# --- Data Portability & Account Deletion ---
@router.get("/export/json")
def export_all_user_data(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    jobs = db.query(JobApplication).filter(JobApplication.user_id == user.id).all()
    resumes = db.query(Resume).filter(Resume.user_id == user.id).all()
    reminders = db.query(Reminder).filter(Reminder.user_id == user.id).all()
    searches = db.query(SavedSearch).filter(SavedSearch.user_id == user.id).all()
    research = db.query(CompanyResearch).filter(CompanyResearch.user_id == user.id).all()

    return {
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name},
        "applications": [{"id": j.id, "company": j.company, "role": j.role, "status": j.status} for j in jobs],
        "resumes": [{"id": r.id, "title": r.title, "filename": r.filename} for r in resumes],
        "reminders": [{"id": rem.id, "title": rem.title, "due_at": rem.due_at.isoformat() if rem.due_at else None} for rem in reminders],
        "saved_searches": [{"id": s.id, "name": s.name, "role": s.role} for s in searches],
        "company_research": [{"id": c.id, "company_name": c.company_name} for c in research],
    }


@router.delete("/account")
def delete_account(
    payload: AccountDeleteConfirm,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if payload.confirmation != "DELETE":
        raise HTTPException(status_code=400, detail="Confirmation must be 'DELETE'")

    storage_root = Path(os.getenv("RESUME_STORAGE_DIR", "storage/resumes"))
    resumes = db.query(Resume).filter(Resume.user_id == user.id).all()
    for r in resumes:
        if r.storage_key:
            file_path = storage_root / r.storage_key
            if file_path.exists():
                file_path.unlink(missing_ok=True)

    db.delete(user)
    db.commit()
    response.delete_cookie("applyos_token")
    return {"status": "account_deleted"}
