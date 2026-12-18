from datetime import datetime
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, EmailStr, Field

JobStatus = Literal["Saved", "Applied", "OA", "Interview", "Offer", "Rejected"]


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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
    graduation_year: Optional[int] = Field(None, ge=1900, le=2100)
    degree: Optional[str] = None
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    active_backlogs: Optional[int] = Field(None, ge=0)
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
    graduation_year: Optional[int]
    degree: Optional[str]
    cgpa: Optional[float]
    active_backlogs: int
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


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class JobCreate(BaseModel):
    company: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=255)
    location: str = "Remote"
    employment_type: str = "Internship"
    salary_range: str = ""
    job_url: str = ""
    status: JobStatus = "Saved"
    position: int = 0
    description: str = ""
    applied_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    interview_date: Optional[datetime] = None
    follow_up_date: Optional[datetime] = None
    rejection_reason: str = ""
    interview_rounds: List[str] = Field(default_factory=list)
    recruiter_name: str = ""
    recruiter_email: str = ""
    next_action: str = ""
    notes: str = ""


class JobUpdate(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    location: Optional[str] = None
    employment_type: Optional[str] = None
    salary_range: Optional[str] = None
    job_url: Optional[str] = None
    status: Optional[JobStatus] = None
    position: Optional[int] = None
    description: Optional[str] = None
    applied_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    interview_date: Optional[datetime] = None
    follow_up_date: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    interview_rounds: Optional[List[str]] = None
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[str] = None
    next_action: Optional[str] = None
    notes: Optional[str] = None


class JobOut(BaseModel):
    id: int
    user_id: int
    company: str
    role: str
    location: str
    employment_type: Optional[str] = "Internship"
    salary_range: Optional[str] = ""
    job_url: str
    status: str
    position: int
    description: str
    applied_date: Optional[datetime] = None
    deadline: Optional[datetime]
    interview_date: Optional[datetime]
    follow_up_date: Optional[datetime]
    rejection_reason: Optional[str] = ""
    interview_rounds: List[str] = Field(default_factory=list)
    recruiter_name: Optional[str] = ""
    recruiter_email: Optional[str] = ""
    next_action: Optional[str] = ""
    notes: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class PaginatedJobsOut(BaseModel):
    items: List[JobOut]
    total: int
    page: int
    page_size: int


class ApplicationEventOut(BaseModel):
    id: int
    job_id: int
    event_type: str
    from_status: Optional[str]
    to_status: Optional[str]
    summary: str
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class ReminderCreate(BaseModel):
    job_id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=255)
    reminder_type: Literal["interview", "deadline", "follow_up", "oa", "custom"] = "custom"
    due_at: datetime


class ReminderUpdate(BaseModel):
    title: Optional[str] = None
    due_at: Optional[datetime] = None
    is_completed: Optional[bool] = None
    is_dismissed: Optional[bool] = None


class ReminderOut(BaseModel):
    id: int
    user_id: int
    job_id: Optional[int]
    title: str
    reminder_type: str
    due_at: datetime
    is_completed: bool
    is_dismissed: bool
    notified_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class NotificationOut(BaseModel):
    id: int
    user_id: int
    reminder_id: Optional[int]
    title: str
    message: str
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class ResumeOut(BaseModel):
    id: int
    user_id: int
    title: str
    filename: str
    raw_text: str
    extracted_skills: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class MatchRequest(BaseModel):
    resume_id: int
    job_id: Optional[int] = None
    job_description: Optional[str] = None


class EvidenceItem(BaseModel):
    skill: str
    resume_snippet: str
    jd_snippet: str


class MatchOut(BaseModel):
    id: int
    resume_id: int
    job_id: Optional[int]
    overall_score: float
    semantic_similarity: float
    skill_coverage: float
    matched_skills: List[str]
    missing_skills: List[str]
    evidence: List[EvidenceItem]
    recommendations: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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


class InterviewGenerateRequest(BaseModel):
    job_id: Optional[int] = None
    resume_id: Optional[int] = None
    job_description: Optional[str] = None


class InterviewQuestion(BaseModel):
    id: str
    category: Literal["Technical", "Behavioral", "Resume Deep-Dive", "System Design"]
    question: str
    rubric: List[str]


class InterviewEvaluateRequest(BaseModel):
    session_id: int
    question_id: str
    answer: str = Field(..., min_length=10)


class InterviewEvaluation(BaseModel):
    question_id: str
    score: float
    strengths: List[str]
    improvements: List[str]
    rubric_hits: List[str]


class InterviewSessionOut(BaseModel):
    id: int
    job_id: Optional[int]
    resume_id: Optional[int]
    questions: List[InterviewQuestion]
    evaluations: List[InterviewEvaluation]
    weak_areas: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Phase 2: Career Profile & Structured Extraction ----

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
