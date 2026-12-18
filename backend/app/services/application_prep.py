from typing import Any, Dict, List, Optional
from app.models import CareerProfile, JobApplication, Resume
from app.services.resume_extractor import normalize_skills


def prepare_application_materials(
    job: JobApplication,
    profile: Optional[CareerProfile],
    resumes: List[Resume],
) -> Dict[str, Any]:
    jd_skills = [s["skill_name"] for s in normalize_skills(f"{job.role}\n{job.description or ''}")]
    profile_skills = {s.skill_name.lower() for s in (profile.skills if profile else [])}
    matched = [s for s in jd_skills if s in profile_skills]
    missing = [s for s in jd_skills if s not in profile_skills]

    best_resume = resumes[0] if resumes else None
    if resumes and jd_skills:
        best_resume = max(
            resumes,
            key=lambda r: len({s.lower() for s in (r.extracted_skills or [])} & set(jd_skills)),
        )

    tailored_suggestions = []
    if matched:
        tailored_suggestions.append(f"Emphasize your experience with {', '.join(matched[:5])} at the top of your resume.")
    if missing:
        tailored_suggestions.append(f"If you have exposure to {', '.join(missing[:3])}, add concrete bullet points for them.")
    if profile and profile.projects:
        tailored_suggestions.append(f"Highlight project '{profile.projects[0].name}' as evidence for {job.role}.")

    cover_letter_draft = (
        f"Dear {job.company} Hiring Team,\n\n"
        f"I am excited to apply for the {job.role} position. "
        f"My background includes {', '.join(matched[:4]) if matched else 'software engineering'}, "
        "and I enjoy building reliable, well-tested systems.\n\n"
        "Thank you for your consideration.\n"
        "[Review and personalize before sending]"
    )

    checklist = [
        {"item": "Resume selected", "done": best_resume is not None},
        {"item": "Key JD skills verified in profile", "done": len(matched) > 0},
        {"item": "Cover letter reviewed by user", "done": False},
        {"item": "Explicit user approval before submission", "done": False},
    ]

    return {
        "job_id": job.id,
        "recommended_resume_id": best_resume.id if best_resume else None,
        "recommended_resume_title": best_resume.title if best_resume else None,
        "tailored_suggestions": tailored_suggestions,
        "cover_letter_draft": cover_letter_draft,
        "readiness_checklist": checklist,
        "requires_user_approval": True,
    }
