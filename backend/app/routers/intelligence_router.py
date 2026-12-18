from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import (
    CareerGoal,
    CareerProfile,
    CareerRecommendation,
    JobPosting,
    OpportunityAnalysis,
    SkillGap,
    User,
)
from app.services.opportunity_engine import analyze_opportunity, compute_position_delta

router = APIRouter(prefix="/api/intelligence", tags=["Opportunity Intelligence"])


@router.post("/opportunity/{posting_id}", status_code=status.HTTP_201_CREATED)
def run_opportunity_analysis(
    posting_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    posting = db.query(JobPosting).filter(JobPosting.id == posting_id, JobPosting.user_id == user.id).first()
    if not posting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job posting not found")

    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    result = analyze_opportunity(profile, posting)

    record = OpportunityAnalysis(
        user_id=user.id,
        job_posting_id=posting.id,
        job_title=posting.title,
        company_name=posting.company_name,
        **result,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/opportunities")
def list_opportunity_analyses(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (
        db.query(OpportunityAnalysis)
        .filter(OpportunityAnalysis.user_id == user.id)
        .order_by(OpportunityAnalysis.created_at.desc())
        .all()
    )


@router.post("/position-delta/{goal_id}", status_code=status.HTTP_201_CREATED)
def run_position_delta(
    goal_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(CareerGoal.id == goal_id, CareerGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career goal not found")

    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    delta = compute_position_delta(profile, goal)

    db.query(SkillGap).filter(SkillGap.user_id == user.id, SkillGap.goal_id == goal.id).delete()
    db.query(CareerRecommendation).filter(
        CareerRecommendation.user_id == user.id, CareerRecommendation.goal_id == goal.id
    ).delete()

    for g in delta["gaps"]:
        db.add(SkillGap(user_id=user.id, goal_id=goal.id, **g))
    for r in delta["recommendations"]:
        db.add(CareerRecommendation(user_id=user.id, goal_id=goal.id, **r))

    db.commit()
    return delta
