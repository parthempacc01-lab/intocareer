from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    jobs = relationship("JobApplication", back_populates="owner", cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="owner", cascade="all, delete-orphan")
    interviews = relationship("InterviewSession", back_populates="owner", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="owner", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="owner", cascade="all, delete-orphan")
    career_profile = relationship("CareerProfile", back_populates="owner", uselist=False, cascade="all, delete-orphan")
    career_goals = relationship("CareerGoal", back_populates="owner", cascade="all, delete-orphan")


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    location = Column(String(255), default="Remote")
    employment_type = Column(String(64), default="Internship")
    salary_range = Column(String(128), default="")
    job_url = Column(String(512), default="")
    status = Column(String(50), default="Saved", index=True)  # Saved -> Applied -> OA -> Interview -> Offer / Rejected
    position = Column(Integer, default=0)
    description = Column(Text, default="")
    applied_date = Column(DateTime(timezone=True), nullable=True)
    deadline = Column(DateTime(timezone=True), nullable=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    follow_up_date = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, default="")
    interview_rounds = Column(JSON, default=list)
    recruiter_name = Column(String(255), default="")
    recruiter_email = Column(String(255), default="")
    next_action = Column(String(255), default="")
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    owner = relationship("User", back_populates="jobs")
    matches = relationship("MatchAnalysis", back_populates="job", cascade="all, delete-orphan")
    events = relationship("ApplicationEvent", back_populates="job", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="job", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    storage_key = Column(String(512), default="")
    file_size_bytes = Column(Integer, default=0)
    raw_text = Column(Text, nullable=False)
    extracted_skills = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    owner = relationship("User", back_populates="resumes")
    matches = relationship("MatchAnalysis", back_populates="resume", cascade="all, delete-orphan")


class MatchAnalysis(Base):
    __tablename__ = "match_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_applications.id", ondelete="SET NULL"), nullable=True)
    job_description = Column(Text, nullable=False)
    overall_score = Column(Float, nullable=False)
    semantic_similarity = Column(Float, nullable=False)
    skill_coverage = Column(Float, nullable=False)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    evidence = Column(JSON, default=list)
    recommendations = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    resume = relationship("Resume", back_populates="matches")
    job = relationship("JobApplication", back_populates="matches")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("job_applications.id", ondelete="SET NULL"), nullable=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    questions = Column(JSON, default=list)
    evaluations = Column(JSON, default=list)
    weak_areas = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    owner = relationship("User", back_populates="interviews")


class ApplicationEvent(Base):
    __tablename__ = "application_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False)  # created | status_change | note | interview
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=True)
    summary = Column(String(512), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)

    job = relationship("JobApplication", back_populates="events")


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    reminder_type = Column(String(50), default="custom")  # interview | deadline | follow_up | oa | custom
    due_at = Column(DateTime(timezone=True), nullable=False, index=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    is_dismissed = Column(Boolean, default=False, nullable=False)
    notified_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    owner = relationship("User", back_populates="reminders")
    job = relationship("JobApplication", back_populates="reminders")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    reminder_id = Column(Integer, ForeignKey("reminders.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(255), nullable=False)
    message = Column(String(512), nullable=False)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, index=True)

    owner = relationship("User", back_populates="notifications")


class CareerProfile(Base):
    __tablename__ = "career_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    headline = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)
    location = Column(String(255), nullable=True)
    years_of_experience = Column(Float, default=0.0)
    graduation_year = Column(Integer, nullable=True)
    degree = Column(String(255), nullable=True)
    cgpa = Column(Float, nullable=True)
    active_backlogs = Column(Integer, default=0)
    certifications = Column(JSON, default=list)
    achievements = Column(JSON, default=list)
    confidence_scores = Column(JSON, default=dict)
    confirmed_fields = Column(JSON, default=list)
    source_resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    owner = relationship("User", back_populates="career_profile")
    experiences = relationship("Experience", back_populates="profile", cascade="all, delete-orphan")
    educations = relationship("Education", back_populates="profile", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="profile", cascade="all, delete-orphan")
    skills = relationship("ProfileSkill", back_populates="profile", cascade="all, delete-orphan")
    versions = relationship("ProfileVersion", back_populates="profile", cascade="all, delete-orphan")


class ProfileVersion(Base):
    __tablename__ = "profile_versions"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    snapshot = Column(JSON, nullable=False)
    change_reason = Column(String(255), default="manual_update")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("CareerProfile", back_populates="versions")


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    start_date = Column(String(50), nullable=True)
    end_date = Column(String(50), nullable=True)
    is_current = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    highlights = Column(JSON, default=list)
    is_user_confirmed = Column(Boolean, default=False)
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("CareerProfile", back_populates="experiences")


class Education(Base):
    __tablename__ = "educations"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    institution = Column(String(255), nullable=False)
    degree = Column(String(255), nullable=True)
    field_of_study = Column(String(255), nullable=True)
    start_date = Column(String(50), nullable=True)
    end_date = Column(String(50), nullable=True)
    gpa = Column(String(30), nullable=True)
    is_user_confirmed = Column(Boolean, default=False)
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("CareerProfile", back_populates="educations")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    url = Column(String(512), nullable=True)
    technologies = Column(JSON, default=list)
    highlights = Column(JSON, default=list)
    is_user_confirmed = Column(Boolean, default=False)
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("CareerProfile", back_populates="projects")


class NormalizedSkill(Base):
    __tablename__ = "normalized_skills"

    id = Column(Integer, primary_key=True, index=True)
    canonical_name = Column(String(120), unique=True, index=True, nullable=False)
    category = Column(String(80), nullable=False, default="technical")
    aliases = Column(JSON, default=list)


class ProfileSkill(Base):
    __tablename__ = "profile_skills"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(120), nullable=False, index=True)
    normalized_skill_id = Column(Integer, ForeignKey("normalized_skills.id", ondelete="SET NULL"), nullable=True)
    category = Column(String(80), nullable=False, default="technical")
    proficiency = Column(String(50), default="intermediate")
    is_user_confirmed = Column(Boolean, default=False)
    confidence = Column(Float, default=0.85)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    profile = relationship("CareerProfile", back_populates="skills")
    normalized_skill = relationship("NormalizedSkill")


class CareerGoal(Base):
    __tablename__ = "career_goals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_title = Column(String(255), nullable=False)
    preferred_industries = Column(JSON, default=list)
    preferred_locations = Column(JSON, default=list)
    work_mode = Column(String(50), default="hybrid")  # remote | hybrid | onsite
    experience_level = Column(String(80), default="entry")  # intern | entry | mid | senior
    preferred_technologies = Column(JSON, default=list)
    min_salary = Column(Integer, nullable=True)
    max_salary = Column(Integer, nullable=True)
    career_interests = Column(Text, nullable=True)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    owner = relationship("User", back_populates="career_goals")


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    industry = Column(String(120), nullable=True)
    website = Column(String(512), nullable=True)
    description = Column(Text, nullable=True)
    headquarters = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    postings = relationship("JobPosting", back_populates="company")


class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    company_name = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    work_mode = Column(String(50), default="hybrid")
    employment_type = Column(String(80), default="full_time")  # internship | full_time | contract
    experience_level = Column(String(80), nullable=True)
    education_requirements = Column(String(255), nullable=True)
    salary_info = Column(String(120), nullable=True)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list)
    preferred_skills = Column(JSON, default=list)
    application_url = Column(String(512), nullable=True)
    source_name = Column(String(120), default="manual")
    posted_at = Column(String(80), nullable=True)
    deadline = Column(DateTime(timezone=True), nullable=True)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow)
    is_saved = Column(Boolean, default=True)

    company = relationship("Company", back_populates="postings")


class OpportunityAnalysis(Base):
    __tablename__ = "opportunity_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id", ondelete="CASCADE"), nullable=True, index=True)
    job_title = Column(String(255), nullable=False)
    company_name = Column(String(255), nullable=False)
    overall_score = Column(Float, nullable=False)
    skill_score = Column(Float, nullable=False)
    experience_score = Column(Float, nullable=False)
    project_score = Column(Float, nullable=False)
    education_score = Column(Float, nullable=False)
    location_score = Column(Float, nullable=False)
    methodology = Column(Text, nullable=False)
    strong_matches = Column(JSON, default=list)
    partial_matches = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    project_evidence = Column(JSON, default=list)
    experience_evidence = Column(JSON, default=list)
    improvement_areas = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SkillGap(Base):
    __tablename__ = "skill_gaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    goal_id = Column(Integer, ForeignKey("career_goals.id", ondelete="CASCADE"), nullable=True, index=True)
    skill_name = Column(String(120), nullable=False)
    priority = Column(String(30), default="high")  # high | medium | low
    rationale = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    goal_id = Column(Integer, ForeignKey("career_goals.id", ondelete="CASCADE"), nullable=True, index=True)
    category = Column(String(80), nullable=False)  # learning | project | exercise | milestone
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), default="Career Coach Session")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan")


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(30), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    evidence = Column(JSON, default=list)
    uncertainty_notes = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    conversation = relationship("Conversation", back_populates="messages")


class AgentSession(Base):
    __tablename__ = "agent_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True)
    intent = Column(String(80), nullable=False)
    status = Column(String(40), default="completed")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AgentExecutionLog(Base):
    __tablename__ = "agent_execution_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("agent_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_name = Column(String(80), nullable=False)
    step_order = Column(Integer, nullable=False)
    output_summary = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class EligibilityProfile(Base):
    __tablename__ = "eligibility_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    graduation_year = Column(Integer, nullable=True)
    degree = Column(String(120), default="")
    branch = Column(String(120), default="")
    cgpa_or_percentage = Column(Float, nullable=True)
    active_backlogs = Column(Integer, default=0)
    preferred_locations = Column(JSON, default=list)
    work_modes = Column(JSON, default=list)
    experience_years = Column(Float, default=0.0)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class SkillGapRecommendation(Base):
    __tablename__ = "skill_gap_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill = Column(String(120), nullable=False)
    priority = Column(String(32), default="high")  # high | medium | low
    learning_topic = Column(String(255), default="")
    project_suggestion = Column(Text, default="")
    next_step = Column(Text, default="")
    status = Column(String(32), default="planned")  # planned | completed
    created_at = Column(DateTime(timezone=True), default=utcnow)


class PlacementPrepItem(Base):
    __tablename__ = "placement_prep_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(64), nullable=False)  # DSA | Core CS | Aptitude | Communication | Projects
    title = Column(String(255), nullable=False)
    progress_percent = Column(Integer, default=0)
    notes = Column(Text, default="")
    target_date = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class CompanyPrepPlan(Base):
    __tablename__ = "company_prep_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company_name = Column(String(255), nullable=False)
    target_role = Column(String(255), nullable=False)
    topics = Column(JSON, default=list)
    practice_questions = Column(JSON, default=list)
    milestones = Column(JSON, default=list)
    notes = Column(Text, default="")
    useful_links = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class ApplicationChecklistItem(Base):
    __tablename__ = "application_checklist_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=True, index=True)
    category = Column(String(64), default="custom")  # resume | cover_letter | transcript | portfolio | documents | custom
    label = Column(String(255), nullable=False)
    is_checked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class OfferComparison(Base):
    __tablename__ = "offer_comparisons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    role = Column(String(255), nullable=False)
    salary_or_stipend = Column(String(128), default="")
    location = Column(String(255), default="")
    work_mode = Column(String(64), default="hybrid")
    duration = Column(String(128), default="")
    responsibilities = Column(Text, default="")
    benefits = Column(Text, default="")
    notes = Column(Text, default="")
    decision_status = Column(String(64), default="considering")  # considering | accepted | declined
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    role = Column(String(255), default="")
    location = Column(String(255), default="")
    skills = Column(JSON, default=list)
    work_mode = Column(String(64), default="")
    employment_type = Column(String(64), default="")
    email_alerts_enabled = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class CompanyResearch(Base):
    __tablename__ = "company_research"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    company_name = Column(String(255), nullable=False)
    website = Column(String(512), default="")
    industry = Column(String(120), default="")
    location = Column(String(255), default="")
    hiring_notes = Column(Text, default="")
    recruiter_notes = Column(Text, default="")
    interview_experience_notes = Column(Text, default="")
    prep_resources = Column(JSON, default=list)
    useful_links = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)
