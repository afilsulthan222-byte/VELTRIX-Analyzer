"""SQLAlchemy ORM models for all VELTRIX domain entities."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    profile: Mapped[Optional["UserProfile"]] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    resumes: Mapped[list["Resume"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    headline: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    college: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    degree: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    graduation_year: Mapped[str] = mapped_column(String(10), default="", nullable=False)
    location: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    target_role: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="profile")


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="My Resume", nullable=False)
    source: Mapped[str] = mapped_column(String(30), default="builder", nullable=False)  # builder | upload
    original_filename: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    stored_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    personal_info: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    extracted_evidence: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    missing_sections: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    recommendations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    completion_pct: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    ai_mode: Mapped[str] = mapped_column(String(80), default="deterministic_fallback", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="resumes")
    skills: Mapped[list["Skill"]] = relationship(back_populates="resume", cascade="all, delete-orphan")
    educations: Mapped[list["Education"]] = relationship(back_populates="resume", cascade="all, delete-orphan")
    projects: Mapped[list["Project"]] = relationship(back_populates="resume", cascade="all, delete-orphan")
    experiences: Mapped[list["Experience"]] = relationship(back_populates="resume", cascade="all, delete-orphan")
    certifications: Mapped[list["Certification"]] = relationship(back_populates="resume", cascade="all, delete-orphan")


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    resume_id: Mapped[Optional[int]] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(80), default="Technical", nullable=False)
    skill_type: Mapped[str] = mapped_column(String(30), default="technical", nullable=False)  # technical | soft
    evidence_snippet: Mapped[str] = mapped_column(Text, default="", nullable=False)
    has_evidence: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    proficiency_note: Mapped[str] = mapped_column(String(80), default="self_reported", nullable=False)

    resume: Mapped[Optional["Resume"]] = relationship(back_populates="skills")


class Education(Base):
    __tablename__ = "education"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    institution: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    degree: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    field_of_study: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    start_year: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    end_year: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    grade: Mapped[str] = mapped_column(String(40), default="", nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="educations")


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    tech_stack: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    link: Mapped[str] = mapped_column(String(300), default="", nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="projects")


class Experience(Base):
    __tablename__ = "experience"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    company: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    duration: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="experiences")


class Certification(Base):
    __tablename__ = "certifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    issuer: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    year: Mapped[str] = mapped_column(String(20), default="", nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="certifications")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    company: Mapped[str] = mapped_column(String(150), default="Sample Role Template", nullable=False)
    location: Mapped[str] = mapped_column(String(150), default="Remote / Hybrid", nullable=False)
    experience_level: Mapped[str] = mapped_column(String(60), default="Entry / Intern", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    qualifications: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    application_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_sample: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class JobMatch(Base):
    __tablename__ = "job_matches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    resume_id: Mapped[Optional[int]] = mapped_column(ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    job_id: Mapped[Optional[int]] = mapped_column(ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)
    job_title: Mapped[str] = mapped_column(String(200), nullable=False)
    compatibility_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    required_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    preferred_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    formula_note: Mapped[str] = mapped_column(Text, default="", nullable=False)
    review_notes: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    ai_mode: Mapped[str] = mapped_column(String(80), default="deterministic_fallback", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    gaps: Mapped[list["SkillGap"]] = relationship(back_populates="match", cascade="all, delete-orphan")


class SkillGap(Base):
    __tablename__ = "skill_gaps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_match_id: Mapped[int] = mapped_column(ForeignKey("job_matches.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    skill_group: Mapped[str] = mapped_column(String(20), nullable=False)  # required | preferred
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # Found | Unverified | Missing
    evidence_snippet: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="", nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    next_step: Mapped[str] = mapped_column(Text, default="", nullable=False)

    match: Mapped["JobMatch"] = relationship(back_populates="gaps")


class Assessment(Base):
    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    criteria: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    practical_task: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    results: Mapped[list["AssessmentResult"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class AssessmentResult(Base):
    __tablename__ = "assessment_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)  # 0 to 100 indicative score
    indicative_level: Mapped[str] = mapped_column(String(40), nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    uncertainty_note: Mapped[str] = mapped_column(Text, nullable=False)
    ai_mode: Mapped[str] = mapped_column(String(80), default="deterministic_fallback", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    assessment: Mapped["Assessment"] = relationship(back_populates="results")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    topic: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(30), default="Beginner", nullable=False)
    duration: Mapped[str] = mapped_column(String(60), default="Self-paced", nullable=False)
    resource_type: Mapped[str] = mapped_column(String(30), default="Docs", nullable=False)  # Docs | YouTube | Course
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    url_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_demo_catalogue: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    recommendation_reason: Mapped[str] = mapped_column(Text, default="", nullable=False)


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    job_match_id: Mapped[Optional[int]] = mapped_column(ForeignKey("job_matches.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    target_role: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    items: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    review_status: Mapped[str] = mapped_column(String(40), default="approved", nullable=False)
    review_notes: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    ai_mode: Mapped[str] = mapped_column(String(80), default="deterministic_fallback", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ProgressRecord(Base):
    __tablename__ = "progress_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # resume_updated | skill_learned | assessment | roadmap_step | job_match
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    detail: Mapped[str] = mapped_column(Text, default="", nullable=False)
    metric_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    current_state: Mapped[str] = mapped_column(String(60), default="welcome", nullable=False)
    collected_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    consent_to_save: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    sender: Mapped[str] = mapped_column(String(20), nullable=False)  # user | vela
    content: Mapped[str] = mapped_column(Text, nullable=False)
    mode: Mapped[str] = mapped_column(String(60), default="deterministic_fallback", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")


class RoadmapPhase(Base):
    __tablename__ = "roadmap_phases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phase_number: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    objectives: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    technologies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    dependencies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    deliverables: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="PLANNED", nullable=False)  # DONE | IN PROGRESS | NEXT | PLANNED | BLOCKED
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    tasks: Mapped[list["RoadmapTask"]] = relationship(
        back_populates="phase",
        cascade="all, delete-orphan",
        order_by="RoadmapTask.sort_order.asc()",
    )


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    phase_id: Mapped[int] = mapped_column(ForeignKey("roadmap_phases.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    phase: Mapped["RoadmapPhase"] = relationship(back_populates="tasks")


# --- Multi-Career Intelligence & 12-Month Roadmap Models ---


class Career(Base):
    __tablename__ = "careers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    overview: Mapped[str] = mapped_column(Text, default="", nullable=False)
    what_they_do: Mapped[str] = mapped_column(Text, default="", nullable=False)
    daily_responsibilities: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    required_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    programming_languages: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    tools_technologies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    education_requirements: Mapped[str] = mapped_column(Text, default="", nullable=False)
    career_opportunities: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(30), default="Beginner", nullable=False)
    icon: Mapped[str] = mapped_column(String(60), default="Briefcase", nullable=False)
    estimated_duration: Mapped[str] = mapped_column(String(60), default="12 Months", nullable=False)

    months: Mapped[list["CareerMonth"]] = relationship(
        back_populates="career",
        cascade="all, delete-orphan",
        order_by="CareerMonth.month_number.asc()",
    )
    projects: Mapped[list["CareerProject"]] = relationship(
        back_populates="career",
        cascade="all, delete-orphan",
    )


class CareerMonth(Base):
    __tablename__ = "career_months"
    __table_args__ = (UniqueConstraint("career_id", "month_number", name="uq_career_month"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), index=True, nullable=False)
    month_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    learning_objectives: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    skills_developed: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    tools_to_learn: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    practical_exercises: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    assignments: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    expected_outcomes: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    career: Mapped["Career"] = relationship(back_populates="months")
    topics: Mapped[list["CareerTopic"]] = relationship(back_populates="month", cascade="all, delete-orphan")
    tasks: Mapped[list["CareerTask"]] = relationship(
        back_populates="month",
        cascade="all, delete-orphan",
        order_by="CareerTask.sort_order.asc()",
    )
    resources: Mapped[list["CareerResource"]] = relationship(back_populates="month", cascade="all, delete-orphan")


class CareerTopic(Base):
    __tablename__ = "career_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    month_id: Mapped[int] = mapped_column(ForeignKey("career_months.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)

    month: Mapped["CareerMonth"] = relationship(back_populates="topics")
    resources: Mapped[list["CareerResource"]] = relationship(back_populates="topic", cascade="all, delete-orphan")


class CareerTask(Base):
    __tablename__ = "career_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    month_id: Mapped[int] = mapped_column(ForeignKey("career_months.id", ondelete="CASCADE"), index=True, nullable=False)
    task_name: Mapped[str] = mapped_column(String(250), nullable=False)
    task_description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    month: Mapped["CareerMonth"] = relationship(back_populates="tasks")


class CareerProject(Base):
    __tablename__ = "career_projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), index=True, nullable=False)
    month_id: Mapped[Optional[int]] = mapped_column(ForeignKey("career_months.id", ondelete="SET NULL"), nullable=True)
    project_name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    skills_required: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    technologies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    objectives: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    implementation_tasks: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(30), default="Intermediate", nullable=False)
    is_major: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    career: Mapped["Career"] = relationship(back_populates="projects")


class CareerResource(Base):
    __tablename__ = "career_resources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic_id: Mapped[Optional[int]] = mapped_column(ForeignKey("career_topics.id", ondelete="CASCADE"), nullable=True)
    month_id: Mapped[int] = mapped_column(ForeignKey("career_months.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    resource_url: Mapped[str] = mapped_column(String(500), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(40), default="Docs", nullable=False)
    provider: Mapped[str] = mapped_column(String(120), default="Official Docs", nullable=False)

    topic: Mapped[Optional["CareerTopic"]] = relationship(back_populates="resources")
    month: Mapped["CareerMonth"] = relationship(back_populates="resources")


class UserCareerSelection(Base):
    __tablename__ = "user_career_selections"
    __table_args__ = (UniqueConstraint("user_id", "career_id", name="uq_user_career_selection"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), index=True, nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class UserCareerProgress(Base):
    __tablename__ = "user_career_progress"
    __table_args__ = (UniqueConstraint("user_id", "task_id", name="uq_user_career_task"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), index=True, nullable=False)
    month_id: Mapped[int] = mapped_column(ForeignKey("career_months.id", ondelete="CASCADE"), index=True, nullable=False)
    task_id: Mapped[int] = mapped_column(ForeignKey("career_tasks.id", ondelete="CASCADE"), index=True, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class UserProjectProgress(Base):
    __tablename__ = "user_project_progress"
    __table_args__ = (UniqueConstraint("user_id", "project_id", name="uq_user_career_project"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    career_id: Mapped[int] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), index=True, nullable=False)
    project_id: Mapped[int] = mapped_column(ForeignKey("career_projects.id", ondelete="CASCADE"), index=True, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


# --- Universal Intelligent Scoring & Academic Assessment Models ---


class AcademicDomain(Base):
    __tablename__ = "academic_domains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)


class Degree(Base):
    __tablename__ = "degrees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    education_level: Mapped[str] = mapped_column(String(60), default="Undergraduate", nullable=False)


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    domain_id: Mapped[int] = mapped_column(ForeignKey("academic_domains.id", ondelete="CASCADE"), nullable=False)
    degree_id: Mapped[Optional[int]] = mapped_column(ForeignKey("degrees.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)


class AcademicSubject(Base):
    __tablename__ = "academic_subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    department_id: Mapped[Optional[int]] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"), nullable=True)
    domain_name: Mapped[str] = mapped_column(String(120), default="General", nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    default_max_marks: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class SubjectAssessment(Base):
    __tablename__ = "subject_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    subject_name: Mapped[str] = mapped_column(String(150), nullable=False)
    department_name: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    internal_marks: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    external_marks: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_marks: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    max_marks: Mapped[float] = mapped_column(Float, default=100.0, nullable=False)
    percentage: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    grade: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    academic_year: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    semester: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ScoringProfile(Base):
    __tablename__ = "scoring_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    career_id: Mapped[Optional[int]] = mapped_column(ForeignKey("careers.id", ondelete="CASCADE"), nullable=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    career_title: Mapped[str] = mapped_column(String(150), nullable=False)
    domain_name: Mapped[str] = mapped_column(String(120), default="General", nullable=False)
    required_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    required_weight: Mapped[float] = mapped_column(Float, default=0.80, nullable=False)
    preferred_weight: Mapped[float] = mapped_column(Float, default=0.20, nullable=False)
    readiness_weights: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    formula_version: Mapped[str] = mapped_column(String(30), default="v2.0-universal", nullable=False)


class ScoringResult(Base):
    __tablename__ = "scoring_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    career_id: Mapped[Optional[int]] = mapped_column(ForeignKey("careers.id", ondelete="SET NULL"), nullable=True)
    career_slug: Mapped[str] = mapped_column(String(100), nullable=False)
    career_title: Mapped[str] = mapped_column(String(150), nullable=False)
    skill_match_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    career_readiness_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    academic_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    technical_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    project_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    experience_score: Mapped[Optional[float]] = mapped_column(Float, default=None, nullable=True)
    formula_note: Mapped[str] = mapped_column(Text, default="", nullable=False)
    skill_breakdown: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    readiness_breakdown: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    recommendations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    inputs_snapshot: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)



