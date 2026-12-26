"""Pydantic v2 request and response schemas for the VELTRIX API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth & Profile ---
class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    consent_given: bool = Field(description="Explicit user consent before storing personal data.")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    consent_given: bool
    consent_timestamp: Optional[datetime] = None
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class ProfileUpdate(BaseModel):
    headline: str = Field(default="", max_length=200)
    college: str = Field(default="", max_length=200)
    degree: str = Field(default="", max_length=150)
    graduation_year: str = Field(default="", max_length=10)
    location: str = Field(default="", max_length=150)
    target_role: str = Field(default="", max_length=150)
    bio: str = Field(default="", max_length=2000)


class ProfileOut(ProfileUpdate):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str = ""
    email: str = ""


# --- Resume Builder & Analyser ---
class EducationIn(BaseModel):
    institution: str = ""
    degree: str = ""
    field_of_study: str = ""
    start_year: str = ""
    end_year: str = ""
    grade: str = ""


class ProjectIn(BaseModel):
    title: str = ""
    description: str = ""
    tech_stack: str = ""
    link: str = ""


class ExperienceIn(BaseModel):
    role: str = ""
    company: str = ""
    duration: str = ""
    description: str = ""


class CertificationIn(BaseModel):
    name: str = ""
    issuer: str = ""
    year: str = ""


class ResumeBuildRequest(BaseModel):
    id: Optional[int] = None
    title: str = Field(default="My Resume", max_length=200)
    summary: str = Field(default="", max_length=2500)
    personal_info: Dict[str, Any] = Field(default_factory=dict)
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    education: List[EducationIn] = Field(default_factory=list)
    projects: List[ProjectIn] = Field(default_factory=list)
    experience: List[ExperienceIn] = Field(default_factory=list)
    certifications: List[CertificationIn] = Field(default_factory=list)


class ResumeAnalyseRequest(BaseModel):
    resume_id: Optional[int] = None
    raw_text: Optional[str] = None


class ResumeOut(BaseModel):
    id: int
    title: str
    source: str
    original_filename: Optional[str] = None
    summary: str
    personal_info: Dict[str, Any]
    technical_skills: List[str]
    soft_skills: List[str]
    achievements: List[str]
    education: List[Dict[str, Any]]
    projects: List[Dict[str, Any]]
    experience: List[Dict[str, Any]]
    certifications: List[Dict[str, Any]]
    extracted_evidence: Dict[str, List[str]]
    missing_sections: List[str]
    recommendations: List[str]
    completion_pct: int
    ai_mode: str
    updated_at: Optional[datetime] = None


# --- Jobs & Skill Gaps ---
class JobAnalyzeRequest(BaseModel):
    title: str = Field(default="Target Role", max_length=200)
    company: str = Field(default="Custom Job Description", max_length=150)
    location: str = Field(default="", max_length=150)
    experience_level: str = Field(default="", max_length=60)
    description: str = Field(min_length=20, max_length=20000)
    save: bool = True


class GapAnalysisRequest(BaseModel):
    resume_id: Optional[int] = None
    job_id: Optional[int] = None
    job_title: Optional[str] = None
    job_description: Optional[str] = None
    include_verification: bool = False


class SkillVerifyGenerateRequest(BaseModel):
    skill_name: str = Field(min_length=1, max_length=120)


class SkillVerifyEvaluateRequest(BaseModel):
    assessment_id: int
    user_answer: str = Field(min_length=5, max_length=5000)


class RoadmapToggleRequest(BaseModel):
    roadmap_id: int
    item_id: str
    completed: bool


class ProgressLogRequest(BaseModel):
    event_type: str = Field(default="skill_learned", max_length=50)
    title: str = Field(min_length=2, max_length=200)
    detail: str = Field(default="", max_length=1000)
    metric_value: Optional[float] = None


class ChatRequest(BaseModel):
    session_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=2000)
    consent_to_save: Optional[bool] = None
    current_path: Optional[str] = Field(default=None, max_length=200)
