from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CareerGoalCreate(BaseModel):
    target_title: str
    preferred_industries: List[str] = Field(default_factory=list)
    preferred_locations: List[str] = Field(default_factory=list)
    work_mode: str = "hybrid"
    experience_level: str = "entry"
    preferred_technologies: List[str] = Field(default_factory=list)
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    career_interests: Optional[str] = None
    is_primary: bool = False


class CareerGoalUpdate(BaseModel):
    target_title: Optional[str] = None
    preferred_industries: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    work_mode: Optional[str] = None
    experience_level: Optional[str] = None
    preferred_technologies: Optional[List[str]] = None
    min_salary: Optional[int] = None
    max_salary: Optional[int] = None
    career_interests: Optional[str] = None
    is_primary: Optional[bool] = None


class CareerGoalOut(CareerGoalCreate):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GoalComparisonOut(BaseModel):
    goal_id: int
    target_title: str
    matched_technologies: List[str]
    missing_technologies: List[str]
    technology_coverage: float
    location_match: bool
    experience_gap_summary: str
