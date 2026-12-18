from typing import Any, Dict, List, Optional
from app.models import CareerGoal, CareerProfile, JobPosting


def analyze_opportunity(
    profile: Optional[CareerProfile],
    posting: JobPosting,
    goal: Optional[CareerGoal] = None,
) -> Dict[str, Any]:
    profile_skills = {s.skill_name.lower() for s in (profile.skills if profile else [])}
    req = [s.lower() for s in (posting.required_skills or [])]
    pref = [s.lower() for s in (posting.preferred_skills or [])]

    strong_matches = [s for s in req if s in profile_skills]
    partial_matches = [s for s in pref if s in profile_skills and s not in strong_matches]
    missing_skills = [s for s in req if s not in profile_skills]

    skill_score = round((len(strong_matches) / len(req)) * 100.0, 1) if req else 100.0
    if partial_matches and skill_score < 100.0:
        skill_score = min(100.0, round(skill_score + min(10.0, len(partial_matches) * 3.0), 1))

    yoe = profile.years_of_experience if profile else 0.0
    level_req = {"intern": 0.0, "entry": 0.0, "mid": 2.0, "senior": 5.0}.get(posting.experience_level or "entry", 0.0)
    experience_score = 100.0 if yoe >= level_req else round(max(20.0, (yoe / max(level_req, 1.0)) * 100.0), 1)

    project_evidence: List[str] = []
    if profile:
        for proj in profile.projects:
            techs = {t.lower() for t in (proj.technologies or [])}
            overlap = techs & set(req)
            if overlap:
                project_evidence.append(f"{proj.name} (demonstrates {', '.join(sorted(overlap))})")
    project_score = min(100.0, round(len(project_evidence) * 50.0, 1)) if req else 80.0

    experience_evidence: List[str] = []
    if profile:
        for exp in profile.experiences:
            experience_evidence.append(f"{exp.title} at {exp.company}")

    has_edu = bool(profile and profile.educations)
    education_score = 100.0 if (not posting.education_requirements or has_edu) else 40.0

    user_loc = (profile.location or "").lower() if profile else ""
    post_loc = (posting.location or "").lower()
    if posting.work_mode == "remote" or not post_loc or (user_loc and user_loc in post_loc):
        location_score = 100.0
    else:
        location_score = 60.0

    overall_score = round(
        0.45 * skill_score
        + 0.20 * experience_score
        + 0.15 * project_score
        + 0.10 * education_score
        + 0.10 * location_score,
        1,
    )

    improvement_areas: List[str] = []
    if missing_skills:
        improvement_areas.append(f"Build demonstrable experience in: {', '.join(missing_skills[:5])}")
    if not project_evidence and req:
        improvement_areas.append("Add a project showcasing the core required technologies.")
    if experience_score < 80.0:
        improvement_areas.append(f"Experience ({yoe} yrs) is below typical {posting.experience_level} expectations.")

    methodology = (
        "Deterministic weighted alignment: Skills (45%), Experience (20%), "
        "Project Evidence (15%), Education (10%), Location/Work-Mode (10%). "
        "This measures profile-to-JD alignment, not hiring probability."
    )

    return {
        "overall_score": overall_score,
        "skill_score": skill_score,
        "experience_score": experience_score,
        "project_score": project_score,
        "education_score": education_score,
        "location_score": location_score,
        "methodology": methodology,
        "strong_matches": strong_matches,
        "partial_matches": partial_matches,
        "missing_skills": missing_skills,
        "project_evidence": project_evidence,
        "experience_evidence": experience_evidence,
        "improvement_areas": improvement_areas,
    }


def compute_position_delta(profile: Optional[CareerProfile], goal: CareerGoal) -> Dict[str, Any]:
    profile_skills = {s.skill_name.lower() for s in (profile.skills if profile else [])}
    target_techs = [t.strip() for t in (goal.preferred_technologies or []) if t.strip()]
    missing = [t for t in target_techs if t.lower() not in profile_skills]

    gaps = [
        {
            "skill_name": skill,
            "priority": "high" if idx < 3 else "medium",
            "rationale": f"Required/preferred for target role '{goal.target_title}' but not yet in Career Profile.",
        }
        for idx, skill in enumerate(missing)
    ]

    recommendations: List[Dict[str, Any]] = []
    for idx, skill in enumerate(missing[:4], start=1):
        recommendations.append(
            {
                "category": "learning",
                "title": f"Learn & apply {skill}",
                "description": f"Complete a focused module and build a small service using {skill} for {goal.target_title}.",
                "priority": idx,
            }
        )
    if missing:
        recommendations.append(
            {
                "category": "project",
                "title": f"Build a {goal.target_title} capstone project",
                "description": f"Integrate {', '.join(missing[:3])} into a deployed, documented repository.",
                "priority": len(recommendations) + 1,
            }
        )
        recommendations.append(
            {
                "category": "milestone",
                "title": "Update Career Profile & re-run Opportunity Score",
                "description": "Once completed, add the project and skills to your profile to verify gap closure.",
                "priority": len(recommendations) + 1,
            }
        )

    return {
        "goal_id": goal.id,
        "target_title": goal.target_title,
        "current_skills": sorted(profile_skills),
        "gaps": gaps,
        "recommendations": recommendations,
    }
