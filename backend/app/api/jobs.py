"""Job Discovery & Job Description Analysis endpoints."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.agents.job_analysis import extract_job_requirements
from app.api.deps import get_current_user
from app.core.llm_provider import get_active_ai_mode
from app.database.session import get_db
from app.models.entities import JobDescription, User
from app.schemas.schemas import JobAnalyzeRequest

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def _serialize_job(job: JobDescription) -> Dict[str, Any]:
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "experience_level": job.experience_level,
        "description": job.description,
        "required_skills": job.required_skills or [],
        "preferred_skills": job.preferred_skills or [],
        "qualifications": job.qualifications or [],
        "application_url": job.application_url,
        "is_sample": job.is_sample,
        "created_at": job.created_at,
    }


@router.get("")
def list_jobs(
    q: Optional[str] = Query(default=None),
    skill: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    experience: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    query = db.query(JobDescription).filter(
        or_(JobDescription.is_sample.is_(True), JobDescription.user_id == current_user.id)
    )
    if q and q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(or_(JobDescription.title.ilike(like), JobDescription.description.ilike(like)))
    if location and location.strip():
        query = query.filter(JobDescription.location.ilike(f"%{location.strip()}%"))
    if experience and experience.strip():
        query = query.filter(JobDescription.experience_level.ilike(f"%{experience.strip()}%"))

    rows = query.order_by(JobDescription.is_sample.asc(), JobDescription.created_at.desc()).all()
    if skill and skill.strip():
        sk = skill.strip().lower()
        rows = [
            j
            for j in rows
            if any(sk in s.lower() for s in (j.required_skills or []) + (j.preferred_skills or []))
        ]

    return {
        "items": [_serialize_job(j) for j in rows],
        "disclaimer": (
            "Sample role templates are clearly labelled and are NOT live vacancies. "
            "Paste any real job description using Analyse JD."
        ),
    }


@router.post("/analyse")
def analyse_job(
    payload: JobAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    extracted = extract_job_requirements(payload.description)
    job_out: Dict[str, Any] = {
        "title": payload.title.strip(),
        "company": payload.company.strip() or "Custom Job Description",
        "location": payload.location.strip(),
        "experience_level": payload.experience_level.strip(),
        "description": payload.description,
        "required_skills": extracted["required_skills"],
        "preferred_skills": extracted["preferred_skills"],
        "qualifications": extracted["qualifications"],
        "application_url": None,
        "is_sample": False,
        "ai_mode": get_active_ai_mode(),
    }

    if payload.save:
        row = JobDescription(
            user_id=current_user.id,
            title=job_out["title"],
            company=job_out["company"],
            location=job_out["location"],
            experience_level=job_out["experience_level"],
            description=payload.description,
            required_skills=extracted["required_skills"],
            preferred_skills=extracted["preferred_skills"],
            qualifications=extracted["qualifications"],
            is_sample=False,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        job_out["id"] = row.id

    return job_out
