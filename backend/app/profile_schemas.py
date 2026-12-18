from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ExperienceIn(BaseModel):
    company: str
    title: str
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: Optional[str] = None
    highlights: List[str] = Field(default_factory=list)
    is_user_confirmed: bool = True


class ExperienceOut(ExperienceIn):
    id: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class EducationIn(BaseModel):
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    gpa: Optional[str] = None
    is_user_confirmed: bool = True


class EducationOut(EducationIn):
    id: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectIn(BaseModel):
    name: str
    description: Optional[str] = None
    url: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    highlights: List[str] = Field(default_factory=list)
    is_user_confirmed: bool = True


class ProjectOut(ProjectIn):
    id: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class ProfileSkillIn(BaseModel):
    skill_name: str
    category: str = "technical"
    proficiency: str = "intermediate"
    is_user_confirmed: bool = True


class ProfileSkillOut(ProfileSkillIn):
    id: int
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True


class CareerProfileUpdate(BaseModel):
    headline: Optional[str] = None
    summary: Optional[str] = None
    location: Optional[str] = None
    years_of_experience: Optional[float] = None
    certifications: Optional[List[str]] = None
    achievements: Optional[List[str]] = None
    confirm_fields: List[str] = Field(default_factory=list)


class ProfileVersionOut(BaseModel):
    id: int
    version_number: int
    change_reason: str
    snapshot: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class CareerProfileOut(BaseModel):
    id: int
    user_id: int
    headline: Optional[str]
    summary: Optional[str]
    location: Optional[str]
    years_of_experience: float
    certifications: List[str]
    achievements: List[str]
    confidence_scores: Dict[str, float]
    confirmed_fields: List[str]
    source_resume_id: Optional[int]
    experiences: List[ExperienceOut] = Field(default_factory=list)
    educations: List[EducationOut] = Field(default_factory=list)
    projects: List[ProjectOut] = Field(default_factory=list)
    skills: List[ProfileSkillOut] = Field(default_factory=list)
    updated_at: datetime

    class Config:
        from_attributes = True
