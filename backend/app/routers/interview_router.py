import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import InterviewSession, JobApplication, Resume, User
from app.schemas import (
    InterviewEvaluateRequest,
    InterviewGenerateRequest,
    InterviewSessionOut,
)
from app.services.nlp_engine import extract_skills

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


def _generate_questions(jd_text: str, resume_skills: List[str]) -> List[dict]:
    jd_skills = extract_skills(jd_text) if jd_text else []
    focus_skills = (jd_skills[:3] if jd_skills else resume_skills[:3]) or ["python", "system design", "sql"]

    questions = [
        {
            "id": str(uuid.uuid4())[:8],
            "category": "Technical",
            "question": f"How have you applied {focus_skills[0]} in production or a major project? Walk through a concrete technical challenge and trade-offs.",
            "rubric": ["concrete example", "trade-offs explained", "measurable outcome", "technical depth"],
        },
        {
            "id": str(uuid.uuid4())[:8],
            "category": "Resume Deep-Dive",
            "question": f"Your resume highlights {resume_skills[0] if resume_skills else 'backend engineering'}. How would you scale that architecture to 10x traffic?",
            "rubric": ["bottleneck identification", "caching or indexing", "async processing", "reliability"],
        },
        {
            "id": str(uuid.uuid4())[:8],
            "category": "System Design",
            "question": "Design a rate-limited, fault-tolerant job application tracking API with real-time analytics.",
            "rubric": ["data model", "api design", "caching/queueing", "failure handling"],
        },
        {
            "id": str(uuid.uuid4())[:8],
            "category": "Behavioral",
            "question": "Tell me about a time you disagreed with a teammate on a technical decision. How did you resolve it?",
            "rubric": ["situation", "action", "empathy/data-driven", "result"],
        },
    ]
    return questions


@router.get("", response_model=List[InterviewSessionOut])
def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )


@router.post("/generate", response_model=InterviewSessionOut, status_code=status.HTTP_201_CREATED)
def generate_session(
    payload: InterviewGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    jd_text = payload.job_description or ""
    resume_skills: List[str] = []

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

    if payload.resume_id is not None:
        resume = (
            db.query(Resume)
            .filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
            .first()
        )
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        resume_skills = resume.extracted_skills or []

    questions = _generate_questions(jd_text, resume_skills)
    session = InterviewSession(
        user_id=current_user.id,
        job_id=payload.job_id,
        resume_id=payload.resume_id,
        questions=questions,
        evaluations=[],
        weak_areas=[],
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/progress")
def interview_progress(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sessions = db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).all()
    all_evals = [e for s in sessions for e in (s.evaluations or [])]
    avg_score = round(sum(e.get("score", 0) for e in all_evals) / len(all_evals), 1) if all_evals else 0.0
    weak_areas = sorted({w for s in sessions for w in (s.weak_areas or [])})
    return {
        "total_sessions": len(sessions),
        "total_evaluated_answers": len(all_evals),
        "average_score": avg_score,
        "weak_areas": weak_areas,
        "note": "Text-based answer evaluation measures written structure and rubric coverage, not live spoken delivery.",
    }


@router.post("/evaluate", response_model=InterviewSessionOut)
def evaluate_answer(
    payload: InterviewEvaluateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == payload.session_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    question = next((q for q in session.questions if q["id"] == payload.question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found in session")

    answer_lower = payload.answer.lower()
    rubric = question.get("rubric", [])
    hits = [item for item in rubric if any(tok in answer_lower for tok in item.lower().split())]
    length_bonus = 1.0 if len(payload.answer.split()) >= 35 else 0.5
    raw_score = ((len(hits) / max(len(rubric), 1)) * 0.8 + 0.2 * length_bonus) * 100
    score = round(min(100.0, raw_score), 1)

    strengths = [f"Addressed: {h}" for h in hits] or ["Clear attempt at answering the prompt."]
    missing_rubric = [item for item in rubric if item not in hits]
    improvements = [f"Expand on: {m}" for m in missing_rubric] or ["Great coverage—add quantitative metrics."]

    evaluation = {
        "question_id": payload.question_id,
        "score": score,
        "strengths": strengths,
        "improvements": improvements,
        "rubric_hits": hits,
    }

    evals = [e for e in (session.evaluations or []) if e["question_id"] != payload.question_id]
    evals.append(evaluation)
    session.evaluations = evals

    weak = set(session.weak_areas or [])
    if score < 70:
        weak.add(question["category"])
    session.weak_areas = sorted(weak)

    db.commit()
    db.refresh(session)
    return session


@router.get("/progress")
def interview_progress(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    sessions = db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).all()
    all_evals = [e for s in sessions for e in (s.evaluations or [])]
    avg_score = round(sum(e.get("score", 0) for e in all_evals) / len(all_evals), 1) if all_evals else 0.0
    weak_areas = sorted({w for s in sessions for w in (s.weak_areas or [])})
    return {
        "total_sessions": len(sessions),
        "total_evaluated_answers": len(all_evals),
        "average_score": avg_score,
        "weak_areas": weak_areas,
        "note": "Text-based answer evaluation measures written structure and rubric coverage, not live spoken delivery.",
    }
