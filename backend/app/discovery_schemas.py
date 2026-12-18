from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class JobPostingCreate(BaseModel):
    company_name: str
    title: str
    location: Optional[str] = None
    work_mode: Optional[str] = None
    employment_type: Optional[str] = None
    salary_info: Optional[str] = None
    description: str
    application_url: Optional[str] = None
    source_name: str = "manual"
    posted_at: Optional[str] = None
    deadline: Optional[datetime] = None


class JobPostingOut(BaseModel):
    id: int
    user_id: int
    company_name: str
    title: str
    location: Optional[str]
    work_mode: str
    employment_type: str
    experience_level: Optional[str]
    education_requirements: Optional[str]
    salary_info: Optional[str]
    description: str
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    application_url: Optional[str]
    source_name: str
    posted_at: Optional[str]
    deadline: Optional[datetime]
    retrieved_at: datetime
    is_saved: bool

    class Config:
        from_attributes = True
