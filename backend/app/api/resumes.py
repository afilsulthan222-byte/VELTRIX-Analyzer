"""Resume Builder, Upload, Analyse, List, and Delete endpoints."""

from __future__ import annotations

import os
import re
import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.agents.resume_intelligence import run_resume_intelligence
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.database.session import get_db
from app.models.entities import (
    Certification,
    Education,
    Experience,
    ProgressRecord,
    Project,
    Resume,
    Skill,
    User,
)
from app.schemas.schemas import ResumeAnalyseRequest, ResumeBuildRequest
from app.services.resume_parser import ALLOWED_EXTENSIONS, ResumeParseError, extract_text_from_bytes

router = APIRouter(prefix="/resumes", tags=["Resumes"])


def serialize_resume(resume: Resume) -> Dict[str, Any]:
    tech_skills = [s.name for s in resume.skills if s.skill_type == "technical"]
    soft_skills = [s.name for s in resume.skills if s.skill_type == "soft"]
    achievements = resume.personal_info.get("_achievements", []) if isinstance(resume.personal_info, dict) else []
    personal = {k: v for k, v in (resume.personal_info or {}).items() if not k.startswith("_")}
    return {
        "id": resume.id,
        "title": resume.title,
        "source": resume.source,
        "original_filename": resume.original_filename,
        "summary": resume.summary,
        "personal_info": personal,
        "technical_skills": tech_skills,
        "soft_skills": soft_skills,
        "achievements": achievements,
        "education": [
            {
                "institution": e.institution,
                "degree": e.degree,
                "field_of_study": e.field_of_study,
                "start_year": e.start_year,
                "end_year": e.end_year,
                "grade": e.grade,
            }
            for e in resume.educations
        ],
        "projects": [
            {"title": p.title, "description": p.description, "tech_stack": p.tech_stack, "link": p.link}
            for p in resume.projects
        ],
        "experience": [
            {"role": ex.role, "company": ex.company, "duration": ex.duration, "description": ex.description}
            for ex in resume.experiences
        ],
        "certifications": [
            {"name": c.name, "issuer": c.issuer, "year": c.year}
            for c in resume.certifications
        ],
        "extracted_evidence": resume.extracted_evidence or {},
        "missing_sections": resume.missing_sections or [],
        "recommendations": resume.recommendations or [],
        "completion_pct": resume.completion_pct,
        "ai_mode": resume.ai_mode,
        "updated_at": resume.updated_at,
    }


def _replace_children(db: Session, user_id: int, resume: Resume, data: Dict[str, Any], evidence: Dict[str, List[str]], proof_set: set[str]) -> None:
    resume.skills.clear()
    resume.educations.clear()
    resume.projects.clear()
    resume.experiences.clear()
    resume.certifications.clear()
    db.flush()

    evidence_lower = {k.lower(): v for k, v in (evidence or {}).items()}
    for name in sorted({s.strip() for s in data.get("technical_skills", []) if s.strip()}):
        snips = evidence_lower.get(name.lower(), [])
        resume.skills.append(
            Skill(
                user_id=user_id,
                name=name,
                category="Technical",
                skill_type="technical",
                evidence_snippet=snips[0] if snips else "",
                has_evidence=name.lower() in proof_set,
                proficiency_note="evidence_backed" if name.lower() in proof_set else "listed_unverified",
            )
        )
    for name in sorted({s.strip() for s in data.get("soft_skills", []) if s.strip()}):
        resume.skills.append(
            Skill(
                user_id=user_id,
                name=name,
                category="Soft Skills",
                skill_type="soft",
                has_evidence=name.lower() in proof_set,
            )
        )
    for item in data.get("education", []):
        resume.educations.append(Education(**{k: str(item.get(k, "")) for k in ["institution", "degree", "field_of_study", "start_year", "end_year", "grade"]}))
    for item in data.get("projects", []):
        resume.projects.append(Project(**{k: str(item.get(k, "")) for k in ["title", "description", "tech_stack", "link"]}))
    for item in data.get("experience", []):
        resume.experiences.append(Experience(**{k: str(item.get(k, "")) for k in ["role", "company", "duration", "description"]}))
    for item in data.get("certifications", []):
        resume.certifications.append(Certification(**{k: str(item.get(k, "")) for k in ["name", "issuer", "year"]}))


@router.get("")
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    rows = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.updated_at.desc())
        .all()
    )
    return [serialize_resume(r) for r in rows]


@router.post("/build")
def build_or_update_resume(
    payload: ResumeBuildRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    data = payload.model_dump()
    state = run_resume_intelligence({"resume_data": data})
    enriched = state["resume_profile"]

    if payload.id:
        resume = db.query(Resume).filter(Resume.id == payload.id, Resume.user_id == current_user.id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found.")
    else:
        resume = Resume(user_id=current_user.id, source="builder")
        db.add(resume)

    personal = dict(payload.personal_info or {})
    personal["_achievements"] = payload.achievements
    resume.title = payload.title.strip() or "My Resume"
    resume.summary = payload.summary.strip()
    resume.personal_info = personal
    resume.extracted_evidence = enriched.get("extracted_evidence") or {}
    resume.missing_sections = enriched.get("missing_sections") or []
    resume.recommendations = enriched.get("recommendations") or []
    resume.completion_pct = int(enriched.get("completion_pct") or 0)
    resume.ai_mode = state.get("ai_mode", "deterministic_fallback")

    proof_set = {s.lower() for s in enriched.get("proof_backed_skills") or []}
    _replace_children(db, current_user.id, resume, data, resume.extracted_evidence, proof_set)
    db.add(
        ProgressRecord(
            user_id=current_user.id,
            event_type="resume_updated",
            title=f"Updated resume: {resume.title}",
            detail=f"Completion is now {resume.completion_pct}%.",
            metric_value=float(resume.completion_pct),
        )
    )
    db.commit()
    db.refresh(resume)
    return serialize_resume(resume)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    settings = get_settings()
    raw_name = os.path.basename(file.filename or "resume.pdf")
    safe_ext = os.path.splitext(raw_name.lower())[1]
    if safe_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .pdf and .docx files are allowed.",
        )

    content = await file.read(settings.max_upload_bytes + 1)
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the maximum allowed size of {settings.max_upload_mb} MB.",
        )

    try:
        raw_text = extract_text_from_bytes(raw_name, content)
    except ResumeParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    os.makedirs(settings.upload_dir, exist_ok=True)
    safe_stem = re.sub(r"[^A-Za-z0-9_-]", "_", os.path.splitext(raw_name)[0])[:40]
    stored_filename = f"{current_user.id}_{uuid.uuid4().hex[:10]}_{safe_stem}{safe_ext}"
    stored_path = os.path.join(settings.upload_dir, stored_filename)
    with open(stored_path, "wb") as handle:
        handle.write(content)

    state = run_resume_intelligence({"resume_text": raw_text})
    parsed = state["resume_profile"]

    personal = dict(parsed.get("personal_info") or {})
    personal["_achievements"] = parsed.get("achievements") or []
    resume = Resume(
        user_id=current_user.id,
        title=os.path.splitext(raw_name)[0][:120],
        source="upload",
        original_filename=raw_name,
        stored_path=stored_path,
        summary=parsed.get("summary") or "",
        personal_info=personal,
        raw_text=raw_text,
        extracted_evidence=parsed.get("extracted_evidence") or {},
        missing_sections=parsed.get("missing_sections") or [],
        recommendations=parsed.get("recommendations") or [],
        completion_pct=int(parsed.get("completion_pct") or 0),
        ai_mode=state.get("ai_mode", "deterministic_fallback"),
    )
    db.add(resume)
    db.flush()

    proof_set = {s.lower() for s in parsed.get("proof_backed_skills") or []}
    _replace_children(db, current_user.id, resume, parsed, resume.extracted_evidence, proof_set)
    db.add(
        ProgressRecord(
            user_id=current_user.id,
            event_type="resume_updated",
            title=f"Uploaded & analysed: {raw_name}",
            detail=f"Extracted {len(parsed.get('technical_skills', []))} skills with evidence.",
            metric_value=float(resume.completion_pct),
        )
    )
    db.commit()
    db.refresh(resume)
    return serialize_resume(resume)


@router.post("/analyse")
def analyse_resume(
    payload: ResumeAnalyseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    if payload.resume_id:
        resume = db.query(Resume).filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found.")
        state = run_resume_intelligence({"resume_data": serialize_resume(resume)})
        return {"resume_id": resume.id, "analysis": state["resume_profile"], "uncertain_skills": state.get("uncertain_skills", []), "ai_mode": state.get("ai_mode")}

    if payload.raw_text and len(payload.raw_text.strip()) >= 20:
        state = run_resume_intelligence({"resume_text": payload.raw_text})
        return {"analysis": state["resume_profile"], "uncertain_skills": state.get("uncertain_skills", []), "ai_mode": state.get("ai_mode")}

    raise HTTPException(status_code=400, detail="Provide either a valid resume_id or at least 20 characters of raw_text.")


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    if resume.stored_path and os.path.isfile(resume.stored_path):
        try:
            os.remove(resume.stored_path)
        except OSError:
            pass
    db.delete(resume)
    db.commit()
    return {"deleted": True, "id": resume_id}
