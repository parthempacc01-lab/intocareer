from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import (
    CareerProfile,
    Education,
    Experience,
    NormalizedSkill,
    ProfileSkill,
    ProfileVersion,
    Project,
    Resume,
    User,
)
from app.profile_schemas import (
    CareerProfileOut,
    CareerProfileUpdate,
    EducationIn,
    EducationOut,
    ExperienceIn,
    ExperienceOut,
    ProfileSkillIn,
    ProfileSkillOut,
    ProfileVersionOut,
    ProjectIn,
    ProjectOut,
)
from app.services.resume_extractor import parse_resume_structured

router = APIRouter(prefix="/api/profile", tags=["Career Profile"])


def _get_or_create_profile(db: Session, user: User) -> CareerProfile:
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    if not profile:
        profile = CareerProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def _save_version(db: Session, profile: CareerProfile, reason: str) -> None:
    last = (
        db.query(ProfileVersion)
        .filter(ProfileVersion.profile_id == profile.id)
        .order_by(ProfileVersion.version_number.desc())
        .first()
    )
    next_ver = (last.version_number + 1) if last else 1
    snapshot = {
        "headline": profile.headline,
        "summary": profile.summary,
        "location": profile.location,
        "years_of_experience": profile.years_of_experience,
        "certifications": profile.certifications or [],
        "achievements": profile.achievements or [],
        "skills": [s.skill_name for s in profile.skills],
    }
    db.add(ProfileVersion(profile_id=profile.id, version_number=next_ver, snapshot=snapshot, change_reason=reason))


@router.get("", response_model=CareerProfileOut)
def get_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _get_or_create_profile(db, user)


@router.patch("", response_model=CareerProfileOut)
def update_profile(
    payload: CareerProfileUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = _get_or_create_profile(db, user)
    confirmed = set(profile.confirmed_fields or [])
    data = payload.model_dump(exclude_unset=True, exclude={"confirm_fields"})
    for field, value in data.items():
        setattr(profile, field, value)
        confirmed.add(field)
    confirmed.update(payload.confirm_fields)
    profile.confirmed_fields = sorted(confirmed)
    _save_version(db, profile, "manual_update")
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/sync-resume/{resume_id}", response_model=CareerProfileOut)
def sync_from_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == user.id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    profile = _get_or_create_profile(db, user)
    parsed = parse_resume_structured(resume.raw_text or "")
    confirmed = set(profile.confirmed_fields or [])

    # Never silently replace user-confirmed fields
    if "summary" not in confirmed and parsed.get("summary"):
        profile.summary = parsed["summary"]
    if "certifications" not in confirmed and parsed.get("certifications"):
        profile.certifications = parsed["certifications"]
    if "achievements" not in confirmed and parsed.get("achievements"):
        profile.achievements = parsed["achievements"]

    profile.confidence_scores = parsed.get("confidence_scores", {})
    profile.source_resume_id = resume.id

    # Replace only unconfirmed AI-extracted items
    db.query(Experience).filter(Experience.profile_id == profile.id, Experience.is_user_confirmed == False).delete()  # noqa: E712
    for exp in parsed.get("experiences", []):
        db.add(Experience(profile_id=profile.id, is_user_confirmed=False, **exp))

    db.query(Education).filter(Education.profile_id == profile.id, Education.is_user_confirmed == False).delete()  # noqa: E712
    for edu in parsed.get("educations", []):
        db.add(Education(profile_id=profile.id, is_user_confirmed=False, **edu))

    db.query(Project).filter(Project.profile_id == profile.id, Project.is_user_confirmed == False).delete()  # noqa: E712
    for proj in parsed.get("projects", []):
        db.add(Project(profile_id=profile.id, is_user_confirmed=False, **proj))

    existing_skill_names = {s.skill_name.lower() for s in profile.skills}
    for sk in parsed.get("skills", []):
        if sk["skill_name"].lower() in existing_skill_names:
            continue
        norm = db.query(NormalizedSkill).filter(NormalizedSkill.canonical_name == sk["canonical_name"]).first()
        if not norm:
            norm = NormalizedSkill(canonical_name=sk["canonical_name"], category=sk["category"], aliases=[])
            db.add(norm)
            db.flush()
        db.add(
            ProfileSkill(
                profile_id=profile.id,
                skill_name=sk["skill_name"],
                normalized_skill_id=norm.id,
                category=sk["category"],
                confidence=sk["confidence"],
                is_user_confirmed=False,
            )
        )

    _save_version(db, profile, f"sync_resume_{resume.id}")
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/versions", response_model=list[ProfileVersionOut])
def list_versions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    return (
        db.query(ProfileVersion)
        .filter(ProfileVersion.profile_id == profile.id)
        .order_by(ProfileVersion.version_number.desc())
        .all()
    )


@router.post("/experiences", response_model=ExperienceOut, status_code=status.HTTP_201_CREATED)
def add_experience(payload: ExperienceIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = Experience(profile_id=profile.id, confidence=1.0, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/experiences/{exp_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_experience(exp_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = db.query(Experience).filter(Experience.id == exp_id, Experience.profile_id == profile.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experience not found")
    db.delete(item)
    db.commit()


@router.post("/educations", response_model=EducationOut, status_code=status.HTTP_201_CREATED)
def add_education(payload: EducationIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = Education(profile_id=profile.id, confidence=1.0, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/educations/{edu_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_education(edu_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = db.query(Education).filter(Education.id == edu_id, Education.profile_id == profile.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Education not found")
    db.delete(item)
    db.commit()


@router.post("/projects", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def add_project(payload: ProjectIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = Project(profile_id=profile.id, confidence=1.0, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/projects/{proj_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(proj_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = db.query(Project).filter(Project.id == proj_id, Project.profile_id == profile.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    db.delete(item)
    db.commit()


@router.post("/skills", response_model=ProfileSkillOut, status_code=status.HTTP_201_CREATED)
def add_skill(payload: ProfileSkillIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = ProfileSkill(profile_id=profile.id, confidence=1.0, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(skill_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = _get_or_create_profile(db, user)
    item = db.query(ProfileSkill).filter(ProfileSkill.id == skill_id, ProfileSkill.profile_id == profile.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    db.delete(item)
    db.commit()
