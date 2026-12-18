from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class EligibilityProfileIn(BaseModel):
    graduation_year: Optional[int] = Field(None, ge=1990, le=2040)
    degree: str = ""
    branch: str = ""
    cgpa_or_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    active_backlogs: int = Field(0, ge=0, le=50)
    preferred_locations: List[str] = Field(default_factory=list)
    work_modes: List[str] = Field(default_factory=list)
    experience_years: float = Field(0.0, ge=0.0, le=50.0)


class EligibilityProfileOut(EligibilityProfileIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class EligibilityCheckRequest(BaseModel):
    allowed_graduation_years: List[int] = Field(default_factory=list)
    allowed_degrees: List[str] = Field(default_factory=list)
    allowed_branches: List[str] = Field(default_factory=list)
    min_cgpa_or_percentage: Optional[float] = Field(None, ge=0.0, le=100.0)
    max_active_backlogs: Optional[int] = Field(None, ge=0, le=50)
    required_location: str = ""
    required_work_mode: str = ""
    min_experience_years: Optional[float] = Field(None, ge=0.0, le=50.0)


class EligibilityCheckOut(BaseModel):
    status: str  # Eligible | Possibly eligible / missing information | Not eligible
    reasons: List[str]
    disclaimer: str


class SkillGapRecommendationIn(BaseModel):
    skill: str = Field(..., min_length=1, max_length=120)
    priority: str = Field("high", pattern="^(high|medium|low)$")
    learning_topic: str = ""
    project_suggestion: str = ""
    next_step: str = ""
    status: str = Field("planned", pattern="^(planned|completed)$")


class SkillGapRecommendationUpdate(BaseModel):
    status: str = Field(..., pattern="^(planned|completed)$")


class SkillGapRecommendationOut(SkillGapRecommendationIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class PlacementPrepItemIn(BaseModel):
    category: str = Field(..., pattern="^(DSA|Core CS|Aptitude|Communication|Projects)$")
    title: str = Field(..., min_length=1, max_length=255)
    progress_percent: int = Field(0, ge=0, le=100)
    notes: str = ""
    target_date: Optional[datetime] = None
    is_completed: bool = False


class PlacementPrepItemUpdate(BaseModel):
    progress_percent: Optional[int] = Field(None, ge=0, le=100)
    notes: Optional[str] = None
    is_completed: Optional[bool] = None


class PlacementPrepItemOut(PlacementPrepItemIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class CompanyPrepPlanIn(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=255)
    target_role: str = Field(..., min_length=1, max_length=255)
    topics: List[str] = Field(default_factory=list)
    practice_questions: List[str] = Field(default_factory=list)
    milestones: List[str] = Field(default_factory=list)
    notes: str = ""
    useful_links: List[str] = Field(default_factory=list)


class CompanyPrepPlanOut(CompanyPrepPlanIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class ApplicationChecklistItemIn(BaseModel):
    job_id: Optional[int] = None
    category: str = Field("custom", pattern="^(resume|cover_letter|transcript|portfolio|documents|custom)$")
    label: str = Field(..., min_length=1, max_length=255)
    is_checked: bool = False


class ApplicationChecklistItemUpdate(BaseModel):
    is_checked: bool


class ApplicationChecklistItemOut(ApplicationChecklistItemIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class OfferComparisonIn(BaseModel):
    company: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=255)
    salary_or_stipend: str = ""
    location: str = ""
    work_mode: str = "hybrid"
    duration: str = ""
    responsibilities: str = ""
    benefits: str = ""
    notes: str = ""
    decision_status: str = Field("considering", pattern="^(considering|accepted|declined)$")


class OfferComparisonOut(OfferComparisonIn):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)
