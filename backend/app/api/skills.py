"""Skill Gap Analysis (LangGraph 6-agent workflow) & Skill Verification endpoints."""

from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.skill_verification import evaluate_verification_answer, generate_verification_prompt
from app.api.deps import get_current_user
from app.api.resumes import serialize_resume
from app.database.session import get_db
from app.models.entities import (
    Assessment,
    AssessmentResult,
    JobDescription,
    JobMatch,
    LearningResource,
    LearningRoadmap,
    ProgressRecord,
    Resume,
    SkillGap,
    User,
)
from app.schemas.schemas import (
    GapAnalysisRequest,
    SkillVerifyEvaluateRequest,
    SkillVerifyGenerateRequest,
)
from app.workflows.career_graph import run_career_workflow

router = APIRouter(prefix="/skills", tags=["Skills & Verification"])


@router.post("/gap-analysis")
def run_gap_analysis(
    payload: GapAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    # Resolve resume (latest if omitted)
    resume_query = db.query(Resume).filter(Resume.user_id == current_user.id)
    resume = (
        resume_query.filter(Resume.id == payload.resume_id).first()
        if payload.resume_id
        else resume_query.order_by(Resume.updated_at.desc()).first()
    )
    if not resume:
        raise HTTPException(
            status_code=400,
            detail="Please create or upload a resume first so VELTRIX can compare your real skill evidence.",
        )

    # Resolve job requirements
    job_row = None
    job_reqs = None
    job_title = payload.job_title or "Custom Role"
    job_desc = payload.job_description or ""
    if payload.job_id:
        job_row = db.query(JobDescription).filter(JobDescription.id == payload.job_id).first()
        if not job_row or (not job_row.is_sample and job_row.user_id != current_user.id):
            raise HTTPException(status_code=404, detail="Job description not found.")
        job_title = job_row.title
        job_desc = job_row.description
        job_reqs = {
            "required_skills": job_row.required_skills or [],
            "preferred_skills": job_row.preferred_skills or [],
            "qualifications": job_row.qualifications or [],
        }
    elif len(job_desc.strip()) < 20:
        raise HTTPException(status_code=400, detail="Select a job role or paste at least 20 characters of a job description.")

    resources = [
        {
            "id": r.id,
            "title": r.title,
            "provider": r.provider,
            "topic": r.topic,
            "difficulty": r.difficulty,
            "resource_type": r.resource_type,
            "url": r.url,
            "url_verified": r.url_verified,
            "is_demo_catalogue": r.is_demo_catalogue,
        }
        for r in db.query(LearningResource).all()
    ]

    result = run_career_workflow(
        {
            "resume_data": serialize_resume(resume),
            "job_description": job_desc,
            "job_requirements": job_reqs,
            "include_verification": payload.include_verification,
            "resource_catalog": resources,
        }
    )

    score = result["score_summary"]
    gaps = result["skill_gaps"]
    roadmap_items = result.get("roadmap_items") or []

    match = JobMatch(
        user_id=current_user.id,
        resume_id=resume.id,
        job_id=job_row.id if job_row else None,
        job_title=job_title,
        compatibility_score=score["compatibility_score"],
        required_avg=score["required_avg"],
        preferred_avg=score["preferred_avg"],
        formula_note=score["formula_note"],
        review_notes=result.get("review_notes") or [],
        ai_mode=result.get("ai_mode", "deterministic_fallback"),
    )
    db.add(match)
    db.flush()

    for g in gaps:
        db.add(
            SkillGap(
                job_match_id=match.id,
                user_id=current_user.id,
                skill_name=g["skill_name"],
                skill_group=g["skill_group"],
                status=g["status"],
                evidence_snippet=g["evidence_snippet"],
                reason=g["reason"],
                priority=g["priority"],
                next_step=g["next_step"],
            )
        )

    roadmap = LearningRoadmap(
        user_id=current_user.id,
        job_match_id=match.id,
        title=f"Roadmap: {job_title}",
        target_role=job_title,
        items=roadmap_items,
        review_status=result.get("review_status", "approved"),
        review_notes=result.get("review_notes") or [],
        ai_mode=result.get("ai_mode", "deterministic_fallback"),
    )
    db.add(roadmap)
    db.add(
        ProgressRecord(
            user_id=current_user.id,
            event_type="job_match",
            title=f"Analysed match: {job_title}",
            detail=score["formula_note"],
            metric_value=score["compatibility_score"],
        )
    )
    db.commit()
    db.refresh(match)
    db.refresh(roadmap)

    return {
        "match_id": match.id,
        "roadmap_id": roadmap.id,
        "job_title": job_title,
        "resume_title": resume.title,
        "score_summary": score,
        "gaps": gaps,
        "roadmap_items": roadmap_items,
        "verification_prompts": result.get("verification_prompts") or [],
        "review_status": result.get("review_status", "approved"),
        "review_notes": result.get("review_notes") or [],
        "orchestrator": result.get("orchestrator", "langgraph"),
        "ai_mode": result.get("ai_mode", "deterministic_fallback"),
    }


@router.post("/verify/generate")
def generate_verification(
    payload: SkillVerifyGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    prompt = generate_verification_prompt(payload.skill_name)
    row = Assessment(
        user_id=current_user.id,
        skill_name=prompt["skill_name"],
        question=prompt["question"],
        criteria=prompt["criteria"],
        practical_task=prompt["practical_task"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"assessment_id": row.id, **prompt}


@router.post("/verify")
def evaluate_verification(
    payload: SkillVerifyEvaluateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    assessment = (
        db.query(Assessment)
        .filter(Assessment.id == payload.assessment_id, Assessment.user_id == current_user.id)
        .first()
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found.")

    eval_result = evaluate_verification_answer(assessment.skill_name, payload.user_answer)
    res_row = AssessmentResult(
        assessment_id=assessment.id,
        user_id=current_user.id,
        user_answer=payload.user_answer,
        score=eval_result["score"],
        indicative_level=eval_result["indicative_level"],
        feedback=eval_result["feedback"],
        uncertainty_note=eval_result["uncertainty_note"],
        ai_mode=eval_result["ai_mode"],
    )
    db.add(res_row)
    db.add(
        ProgressRecord(
            user_id=current_user.id,
            event_type="assessment",
            title=f"Skill check: {assessment.skill_name}",
            detail=f"{eval_result['indicative_level']} ({eval_result['score']}/100)",
            metric_value=eval_result["score"],
        )
    )
    db.commit()
    return {"skill_name": assessment.skill_name, **eval_result}
