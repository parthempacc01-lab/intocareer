from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.models import CareerGoal, CareerProfile, InterviewSession, JobApplication, User


def compute_career_health(db: Session, user: User) -> Dict[str, Any]:
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    goals = db.query(CareerGoal).filter(CareerGoal.user_id == user.id).all()
    primary_goal = next((g for g in goals if g.is_primary), goals[0] if goals else None)
    jobs = db.query(JobApplication).filter(JobApplication.user_id == user.id).all()
    interviews = db.query(InterviewSession).filter(InterviewSession.user_id == user.id).all()

    profile_skills = {s.skill_name.lower() for s in (profile.skills if profile else [])}
    target_techs = [t.lower() for t in (primary_goal.preferred_technologies or [])] if primary_goal else []

    if target_techs:
        matched = len([t for t in target_techs if t in profile_skills])
        skill_cov = round((matched / len(target_techs)) * 100.0, 1)
        skill_exp = f"{matched}/{len(target_techs)} target technologies for '{primary_goal.target_title}' are in your profile."
    else:
        skill_cov = min(100.0, round(len(profile_skills) * 12.5, 1))
        skill_exp = f"{len(profile_skills)} skills recorded in your Career Profile (add a Career Goal for targeted coverage)."

    proj_count = len(profile.projects) if profile else 0
    project_readiness = min(100.0, round(proj_count * 35.0, 1))
    proj_exp = f"{proj_count} project(s) documented in your Career Profile."

    completeness_parts = 0
    if profile:
        if profile.summary:
            completeness_parts += 1
        if profile.experiences:
            completeness_parts += 1
        if profile.educations:
            completeness_parts += 1
        if profile.skills:
            completeness_parts += 1
    resume_completeness = round((completeness_parts / 4.0) * 100.0, 1)
    comp_exp = f"{completeness_parts}/4 core sections (summary, experience, education, skills) populated."

    eval_count = sum(len(s.evaluations or []) for s in interviews)
    interview_prep = min(100.0, round(len(interviews) * 25.0 + eval_count * 10.0, 1))
    int_exp = f"{len(interviews)} interview session(s) and {eval_count} evaluated answer(s)."

    active_jobs = len([j for j in jobs if j.status in ("Applied", "OA", "Interview", "Offer")])
    app_activity = min(100.0, round(len(jobs) * 10.0 + active_jobs * 10.0, 1))
    app_exp = f"{len(jobs)} total application(s), {active_jobs} active beyond Saved."

    goal_progress = 100.0 if primary_goal else 0.0
    if primary_goal and target_techs:
        goal_progress = round(0.4 * 100.0 + 0.6 * skill_cov, 1)
    goal_exp = (
        f"Primary goal: {primary_goal.target_title}."
        if primary_goal
        else "No Career Goal defined yet."
    )

    indicators: List[Dict[str, Any]] = [
        {"key": "skill_coverage", "label": "Skill Coverage", "score": skill_cov, "explanation": skill_exp},
        {"key": "project_readiness", "label": "Project Readiness", "score": project_readiness, "explanation": proj_exp},
        {"key": "resume_completeness", "label": "Resume Completeness", "score": resume_completeness, "explanation": comp_exp},
        {"key": "interview_preparation", "label": "Interview Preparation", "score": interview_prep, "explanation": int_exp},
        {"key": "application_activity", "label": "Application Activity", "score": app_activity, "explanation": app_exp},
        {"key": "career_goal_progress", "label": "Career Goal Progress", "score": goal_progress, "explanation": goal_exp},
    ]

    overall = round(sum(i["score"] for i in indicators) / len(indicators), 1)
    return {"overall_health": overall, "indicators": indicators}
