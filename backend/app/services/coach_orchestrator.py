from typing import Any, Dict, List, Optional, TypedDict
from sqlalchemy.orm import Session

from app.models import (
    AgentExecutionLog,
    AgentSession,
    CareerGoal,
    CareerProfile,
    InterviewSession,
    JobApplication,
    Resume,
    User,
)
from app.services.opportunity_engine import compute_position_delta


class AgentState(TypedDict):
    intent: str
    question: str
    context: Dict[str, Any]
    draft_answer: str
    evidence: List[str]
    uncertainty_notes: List[str]
    traces: List[Dict[str, str]]


def supervisor_route(question: str) -> str:
    q = question.lower()
    if any(k in q for k in ("missing", "gap", "learn", "skill")):
        return "skill_gap"
    if any(k in q for k in ("project", "portfolio", "build")):
        return "project_advice"
    if any(k in q for k in ("interview", "prepare", "question")):
        return "interview_prep"
    if any(k in q for k in ("match", "resume", "job", "application")):
        return "opportunity_match"
    return "general_guidance"


def research_gather(db: Session, user: User) -> Dict[str, Any]:
    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    goals = db.query(CareerGoal).filter(CareerGoal.user_id == user.id).all()
    primary_goal = next((g for g in goals if g.is_primary), goals[0] if goals else None)
    resumes = db.query(Resume).filter(Resume.user_id == user.id).all()
    jobs = db.query(JobApplication).filter(JobApplication.user_id == user.id).all()
    interviews = db.query(InterviewSession).filter(InterviewSession.user_id == user.id).all()

    return {
        "profile": profile,
        "skills": [s.skill_name for s in (profile.skills if profile else [])],
        "projects": [p.name for p in (profile.projects if profile else [])],
        "primary_goal": primary_goal,
        "resume_count": len(resumes),
        "job_count": len(jobs),
        "interview_count": len(interviews),
    }


def intelligence_synthesize(intent: str, context: Dict[str, Any]) -> Dict[str, Any]:
    profile: Optional[CareerProfile] = context["profile"]
    goal: Optional[CareerGoal] = context["primary_goal"]
    skills: List[str] = context["skills"]
    projects: List[str] = context["projects"]
    evidence: List[str] = []
    uncertainty: List[str] = []

    if not profile or not skills:
        uncertainty.append("Your Career Profile has no skills yet; sync a resume or add skills for tailored advice.")
    if not goal:
        uncertainty.append("No primary Career Goal is set; recommendations are general until you define a target role.")

    if intent == "skill_gap" and goal:
        delta = compute_position_delta(profile, goal)
        missing = [g["skill_name"] for g in delta["gaps"]]
        evidence.append(f"Profile skills ({len(skills)}): {', '.join(skills[:8]) or 'none'}")
        evidence.append(f"Target role: {goal.target_title}")
        if missing:
            answer = (
                f"For your target role **{goal.target_title}**, you are currently missing: "
                f"{', '.join(missing)}. Focus on {missing[0]} first."
            )
        else:
            answer = f"You already cover all listed technologies for **{goal.target_title}**."
    elif intent == "project_advice":
        evidence.append(f"Recorded projects ({len(projects)}): {', '.join(projects) or 'none'}")
        if projects:
            answer = f"Your recorded projects ({', '.join(projects)}) provide concrete evidence. Highlight measurable impact and core stack."
        else:
            answer = "You have no projects recorded in your Career Profile yet. Add 1-2 backend/full-stack projects."
    elif intent == "interview_prep":
        evidence.append(f"Interview sessions completed: {context['interview_count']}")
        answer = (
            f"You have {context['interview_count']} interview session(s) on record. "
            "Practice role-specific technical questions and review your weak areas in Interview Prep."
        )
    else:
        evidence.append(f"Applications tracked: {context['job_count']}, Resumes: {context['resume_count']}")
        answer = (
            f"You have {len(skills)} skill(s), {context['resume_count']} resume(s), and "
            f"{context['job_count']} tracked application(s). Keep your Career Profile and target goals updated."
        )

    return {"answer": answer, "evidence": evidence, "uncertainty": uncertainty}


def evaluation_verify(answer: str, evidence: List[str], uncertainty: List[str]) -> Dict[str, Any]:
    grounded = len(evidence) > 0
    return {
        "grounded": grounded,
        "answer": answer,
        "evidence": evidence,
        "uncertainty_notes": uncertainty,
    }


def run_coach_pipeline(
    db: Session,
    user: User,
    conversation_id: int,
    question: str,
) -> Dict[str, Any]:
    intent = supervisor_route(question)
    session = AgentSession(user_id=user.id, conversation_id=conversation_id, intent=intent, status="completed")
    db.add(session)
    db.flush()

    db.add(AgentExecutionLog(session_id=session.id, agent_name="SupervisorAgent", step_order=1, output_summary=f"Routed intent: {intent}"))

    context = research_gather(db, user)
    db.add(AgentExecutionLog(session_id=session.id, agent_name="ResearchAgent", step_order=2, output_summary=f"Loaded {len(context['skills'])} skills, {context['job_count']} jobs"))

    synth = intelligence_synthesize(intent, context)
    db.add(AgentExecutionLog(session_id=session.id, agent_name="IntelligenceAgent", step_order=3, output_summary="Synthesized evidence-backed response"))

    verified = evaluation_verify(synth["answer"], synth["evidence"], synth["uncertainty"])
    db.add(AgentExecutionLog(session_id=session.id, agent_name="EvaluationAgent", step_order=4, output_summary=f"Grounded={verified['grounded']}"))

    return verified
