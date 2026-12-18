from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.goal_schemas import CareerGoalCreate, CareerGoalOut, CareerGoalUpdate, GoalComparisonOut
from app.models import CareerGoal, CareerProfile, User

router = APIRouter(prefix="/api/goals", tags=["Career Goals"])


@router.get("", response_model=List[CareerGoalOut])
def list_goals(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return (
        db.query(CareerGoal)
        .filter(CareerGoal.user_id == user.id)
        .order_by(CareerGoal.is_primary.desc(), CareerGoal.created_at.desc())
        .all()
    )


@router.post("", response_model=CareerGoalOut, status_code=status.HTTP_201_CREATED)
def create_goal(payload: CareerGoalCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.is_primary:
        db.query(CareerGoal).filter(CareerGoal.user_id == user.id).update({"is_primary": False})
    goal = CareerGoal(user_id=user.id, **payload.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@router.patch("/{goal_id}", response_model=CareerGoalOut)
def update_goal(
    goal_id: int,
    payload: CareerGoalUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    goal = db.query(CareerGoal).filter(CareerGoal.id == goal_id, CareerGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career goal not found")
    data = payload.model_dump(exclude_unset=True)
    if data.get("is_primary"):
        db.query(CareerGoal).filter(CareerGoal.user_id == user.id, CareerGoal.id != goal_id).update({"is_primary": False})
    for k, v in data.items():
        setattr(goal, k, v)
    db.commit()
    db.refresh(goal)
    return goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    goal = db.query(CareerGoal).filter(CareerGoal.id == goal_id, CareerGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career goal not found")
    db.delete(goal)
    db.commit()


@router.get("/{goal_id}/compare", response_model=GoalComparisonOut)
def compare_goal_with_profile(goal_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    goal = db.query(CareerGoal).filter(CareerGoal.id == goal_id, CareerGoal.user_id == user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career goal not found")

    profile = db.query(CareerProfile).filter(CareerProfile.user_id == user.id).first()
    profile_skills = {s.skill_name.lower() for s in profile.skills} if profile else set()
    target_techs = [t.strip() for t in (goal.preferred_technologies or []) if t.strip()]

    matched = [t for t in target_techs if t.lower() in profile_skills]
    missing = [t for t in target_techs if t.lower() not in profile_skills]
    coverage = round(len(matched) / len(target_techs), 2) if target_techs else 1.0

    user_loc = (profile.location or "").lower() if profile else ""
    loc_match = (
        goal.work_mode == "remote"
        or not goal.preferred_locations
        or any(loc.lower() in user_loc for loc in goal.preferred_locations)
    )

    yoe = profile.years_of_experience if profile else 0.0
    level_req = {"intern": 0.0, "entry": 0.0, "mid": 2.0, "senior": 5.0}.get(goal.experience_level, 0.0)
    if yoe >= level_req:
        exp_summary = f"Meets {goal.experience_level} level ({yoe} yrs)."
    else:
        exp_summary = f"{round(level_req - yoe, 1)} yrs below typical {goal.experience_level} target ({yoe} yrs)."

    return GoalComparisonOut(
        goal_id=goal.id,
        target_title=goal.target_title,
        matched_technologies=matched,
        missing_technologies=missing,
        technology_coverage=coverage,
        location_match=loc_match,
        experience_gap_summary=exp_summary,
    )
