"""Universal Intelligent Scoring, Academic Subject Assessment & Admin Controls API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.entities import (
    AcademicDomain,
    AcademicSubject,
    Career,
    Degree,
    Department,
    ProgressRecord,
    Resume,
    ScoringProfile,
    ScoringResult,
    Skill,
    SubjectAssessment,
    User,
    UserProfile,
)
from app.services.universal_scoring import (
    compute_career_readiness,
    compute_skill_match,
    evaluate_user_skills_for_profile,
)

router = APIRouter(prefix="/scoring", tags=["Universal Scoring Engine"])


class ManualSkillOverride(BaseModel):
    skill_name: str
    group: str = "required"
    status: str  # Found | Unverified | Missing
    evidence: str = ""
    included: bool = True


class CalculateScoringRequest(BaseModel):
    career_slug: str
    department_name: str = ""
    mode: str = "real"  # real | demo
    manual_overrides: List[ManualSkillOverride] = Field(default_factory=list)
    demo_items: List[ManualSkillOverride] = Field(default_factory=list)


class AcademicMarkRequest(BaseModel):
    subject_name: str = Field(min_length=1, max_length=150)
    department_name: str = Field(default="", max_length=150)
    internal_marks: float = Field(ge=0)
    external_marks: float = Field(ge=0)
    max_marks: float = Field(gt=0)
    grade: str = Field(default="", max_length=20)
    academic_year: str = Field(default="", max_length=20)
    semester: str = Field(default="", max_length=20)
    is_custom: bool = False


class AdminDomainRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    skills: List[str] = Field(default_factory=list)


class AdminSubjectRequest(BaseModel):
    department_id: Optional[int] = None
    domain_name: str = "General"
    name: str = Field(min_length=2, max_length=150)
    default_max_marks: float = Field(default=100.0, gt=0)


class AdminProfileRequest(BaseModel):
    slug: str = Field(min_length=2, max_length=100)
    career_title: str = Field(min_length=2, max_length=150)
    domain_name: str = "General"
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    required_weight: float = Field(default=0.80, ge=0, le=1)
    preferred_weight: float = Field(default=0.20, ge=0, le=1)


def _serialize_profile(p: ScoringProfile) -> Dict[str, Any]:
    return {
        "id": p.id,
        "career_id": p.career_id,
        "slug": p.slug,
        "career_title": p.career_title,
        "domain_name": p.domain_name,
        "required_skills": p.required_skills or [],
        "preferred_skills": p.preferred_skills or [],
        "required_weight": p.required_weight,
        "preferred_weight": p.preferred_weight,
        "readiness_weights": p.readiness_weights or {},
        "formula_version": p.formula_version,
    }


def _build_roadmap_recommendations(
    db: Session,
    career_id: Optional[int],
    skill_breakdown: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    career = db.query(Career).filter(Career.id == career_id).first() if career_id else None
    actionable = [s for s in skill_breakdown if s["status"] in {"Missing", "Unverified"}]
    recs: List[Dict[str, Any]] = []

    for item in actionable[:8]:
        sk = item["skill_name"]
        matched_month = None
        if career:
            for m in career.months:
                blob = " ".join([m.title, m.description, *(m.skills_developed or []), *(m.tools_to_learn or [])]).lower()
                if sk.lower() in blob:
                    matched_month = {
                        "month_number": m.month_number,
                        "month_title": m.title,
                        "sample_task": m.tasks[0].task_name if m.tasks else "",
                    }
                    break
        recs.append(
            {
                "skill_name": sk,
                "status": item["status"],
                "group": item["group"],
                "action": (
                    f"Learn {sk} fundamentals and complete a practical exercise."
                    if item["status"] == "Missing"
                    else f"Add concrete project or lab evidence proving {sk}."
                ),
                "roadmap_link": matched_month,
            }
        )
    return recs


def _gather_user_evidence(db: Session, user: User) -> Dict[str, Any]:
    resumes = db.query(Resume).filter(Resume.user_id == user.id).order_by(Resume.updated_at.desc()).all()
    skills = db.query(Skill).filter(Skill.user_id == user.id).all()
    subjects = db.query(SubjectAssessment).filter(SubjectAssessment.user_id == user.id).all()
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()

    evidence_parts: List[str] = []
    project_count = 0
    exp_count = 0
    cert_count = 0
    soft_count = 0
    claimed: List[str] = [s.name for s in skills]

    for r in resumes:
        if r.summary:
            evidence_parts.append(r.summary)
        for p in r.projects:
            project_count += 1
            evidence_parts.append(f"{p.title} {p.description} {p.tech_stack}")
        for e in r.experiences:
            exp_count += 1
            evidence_parts.append(f"{e.role} {e.company} {e.description}")
        for c in r.certifications:
            cert_count += 1
            evidence_parts.append(f"{c.name} {c.issuer}")
        for s in r.skills:
            if s.skill_type == "soft":
                soft_count += 1
            if s.has_evidence and s.evidence_snippet:
                evidence_parts.append(s.evidence_snippet)

    for subj in subjects:
        evidence_parts.append(subj.subject_name)
        claimed.append(subj.subject_name)

    if profile and profile.bio:
        evidence_parts.append(profile.bio)

    academic_avg = (
        round(sum(s.percentage for s in subjects) / len(subjects), 1)
        if subjects
        else None
    )

    return {
        "evidence_blob": "\n".join(evidence_parts),
        "claimed_skills": claimed,
        "project_count": project_count,
        "experience_count": exp_count,
        "cert_count": cert_count,
        "soft_count": soft_count,
        "academic_avg": academic_avg,
        "subject_count": len(subjects),
    }


@router.get("/careers")
def list_scoring_careers(db: Session = Depends(get_db)) -> Dict[str, Any]:
    profiles = db.query(ScoringProfile).order_by(ScoringProfile.id.asc()).all()
    return {"items": [_serialize_profile(p) for p in profiles]}


@router.get("/education-options")
def get_education_options(db: Session = Depends(get_db)) -> Dict[str, Any]:
    domains = db.query(AcademicDomain).order_by(AcademicDomain.id.asc()).all()
    degrees = db.query(Degree).order_by(Degree.id.asc()).all()
    departments = db.query(Department).order_by(Department.id.asc()).all()
    return {
        "domains": [{"id": d.id, "name": d.name, "description": d.description, "skills": d.skills} for d in domains],
        "degrees": [{"id": g.id, "name": g.name, "education_level": g.education_level} for g in degrees],
        "departments": [{"id": dp.id, "name": dp.name, "domain_id": dp.domain_id, "degree_id": dp.degree_id} for dp in departments],
    }


@router.get("/subjects")
def list_subjects(
    department_id: Optional[int] = Query(default=None),
    domain_name: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(AcademicSubject)
    if department_id is not None:
        q = q.filter(AcademicSubject.department_id == department_id)
    if domain_name and domain_name.strip():
        q = q.filter(AcademicSubject.domain_name.ilike(f"%{domain_name.strip()}%"))
    rows = q.order_by(AcademicSubject.id.asc()).all()
    return {
        "items": [
            {
                "id": s.id,
                "department_id": s.department_id,
                "domain_name": s.domain_name,
                "name": s.name,
                "default_max_marks": s.default_max_marks,
                "is_custom": s.is_custom,
            }
            for s in rows
        ]
    }


@router.get("/skills")
def list_universal_skills(db: Session = Depends(get_db)) -> Dict[str, Any]:
    domains = db.query(AcademicDomain).order_by(AcademicDomain.id.asc()).all()
    return {
        "by_domain": [{"domain": d.name, "skills": d.skills} for d in domains],
    }


@router.get("/profiles/{career_ref}")
def get_scoring_profile(career_ref: str, db: Session = Depends(get_db)) -> Dict[str, Any]:
    prof = (
        db.query(ScoringProfile).filter(ScoringProfile.career_id == int(career_ref)).first()
        if career_ref.isdigit()
        else db.query(ScoringProfile).filter(ScoringProfile.slug == career_ref).first()
    )
    if not prof:
        raise HTTPException(status_code=404, detail="Scoring profile not found.")
    return _serialize_profile(prof)


@router.post("/calculate")
def calculate_universal_score(
    payload: CalculateScoringRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    profile = db.query(ScoringProfile).filter(ScoringProfile.slug == payload.career_slug).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Career scoring profile not found.")

    if payload.mode == "demo":
        items = [
            {
                "skill_name": it.skill_name,
                "group": it.group,
                "status": it.status,
                "score_value": 1.0 if it.status == "Found" else 0.5 if it.status == "Unverified" else 0.0,
                "evidence": it.evidence or ("Demo example evidence" if it.status == "Found" else ""),
                "reason": "Demo sample status.",
                "included": it.included,
            }
            for it in payload.demo_items
        ]
        match = compute_skill_match(items, profile.required_weight, profile.preferred_weight)
        return {
            "mode": "demo",
            "career_title": profile.career_title,
            "career_slug": profile.slug,
            "skill_match_score": match["skill_match_score"],
            "required_avg": match["required_avg"],
            "preferred_avg": match["preferred_avg"],
            "formula_note": match["formula_note"],
            "skill_breakdown": items,
            "disclaimer": "Demo mode uses sample data only — never mixed with real user records.",
        }

    if not current_user:
        raise HTTPException(status_code=401, detail="Please sign in to calculate and save your real user score.")

    ev = _gather_user_evidence(db, current_user)
    override_map = {
        ov.skill_name: {"status": ov.status, "evidence": ov.evidence, "included": ov.included}
        for ov in payload.manual_overrides
    }
    breakdown = evaluate_user_skills_for_profile(
        profile.required_skills or [],
        profile.preferred_skills or [],
        ev["evidence_blob"],
        ev["claimed_skills"],
        override_map,
    )
    for item in breakdown:
        ov = override_map.get(item["skill_name"])
        if ov is not None:
            item["included"] = ov["included"]

    match = compute_skill_match(breakdown, profile.required_weight, profile.preferred_weight)
    readiness = compute_career_readiness(
        technical_score=match["skill_match_score"],
        academic_score=ev["academic_avg"],
        project_count=ev["project_count"],
        experience_count=ev["experience_count"],
        cert_count=ev["cert_count"],
        soft_skill_count=ev["soft_count"],
        weights=profile.readiness_weights,
        has_projects_data=True,
        has_experience_data=ev["experience_count"] > 0,
        has_cert_data=ev["cert_count"] > 0,
        has_soft_data=ev["soft_count"] > 0,
    )
    recs = _build_roadmap_recommendations(db, profile.career_id, breakdown)

    saved = ScoringResult(
        user_id=current_user.id,
        career_id=profile.career_id,
        career_slug=profile.slug,
        career_title=profile.career_title,
        skill_match_score=match["skill_match_score"],
        career_readiness_score=readiness["career_readiness_score"],
        academic_score=ev["academic_avg"],
        technical_score=match["skill_match_score"] or 0.0,
        project_score=readiness["dimensions"].get("practical_projects"),
        experience_score=readiness["dimensions"].get("experience"),
        formula_note=match["formula_note"],
        skill_breakdown=breakdown,
        readiness_breakdown=readiness,
        recommendations=recs,
        inputs_snapshot={
            "department_name": payload.department_name,
            "formula_version": profile.formula_version,
            "subject_count": ev["subject_count"],
            "project_count": ev["project_count"],
        },
    )
    db.add(saved)
    db.add(
        ProgressRecord(
            user_id=current_user.id,
            event_type="scoring_run",
            title=f"Scored for {profile.career_title}",
            detail=f"Skill Match: {match['skill_match_score']}%, Career Readiness: {readiness['career_readiness_score']}%",
            metric_value=match["skill_match_score"],
        )
    )
    db.commit()
    db.refresh(saved)

    return {
        "id": saved.id,
        "mode": "real",
        "career_title": profile.career_title,
        "career_slug": profile.slug,
        "domain_name": profile.domain_name,
        "skill_match_score": match["skill_match_score"],
        "required_avg": match["required_avg"],
        "preferred_avg": match["preferred_avg"],
        "career_readiness_score": readiness["career_readiness_score"],
        "academic_score": ev["academic_avg"],
        "technical_score": match["skill_match_score"],
        "project_score": readiness["dimensions"].get("practical_projects"),
        "experience_score": readiness["dimensions"].get("experience"),
        "formula_note": match["formula_note"],
        "skill_breakdown": breakdown,
        "readiness_breakdown": readiness,
        "recommendations": recs,
        "created_at": saved.created_at,
    }


@router.get("/results")
def list_scoring_results(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    rows = (
        db.query(ScoringResult)
        .filter(ScoringResult.user_id == current_user.id)
        .order_by(ScoringResult.created_at.desc())
        .limit(30)
        .all()
    )
    return {
        "items": [
            {
                "id": r.id,
                "career_slug": r.career_slug,
                "career_title": r.career_title,
                "skill_match_score": r.skill_match_score,
                "career_readiness_score": r.career_readiness_score,
                "academic_score": r.academic_score,
                "formula_note": r.formula_note,
                "created_at": r.created_at,
            }
            for r in rows
        ]
    }


@router.get("/results/{result_id}")
def get_scoring_result(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    row = (
        db.query(ScoringResult)
        .filter(ScoringResult.id == result_id, ScoringResult.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Scoring result not found.")
    return {
        "id": row.id,
        "career_slug": row.career_slug,
        "career_title": row.career_title,
        "skill_match_score": row.skill_match_score,
        "career_readiness_score": row.career_readiness_score,
        "academic_score": row.academic_score,
        "technical_score": row.technical_score,
        "project_score": row.project_score,
        "experience_score": row.experience_score,
        "formula_note": row.formula_note,
        "skill_breakdown": row.skill_breakdown,
        "readiness_breakdown": row.readiness_breakdown,
        "recommendations": row.recommendations,
        "inputs_snapshot": row.inputs_snapshot,
        "created_at": row.created_at,
    }


@router.get("/academic")
def get_academic_marks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    rows = (
        db.query(SubjectAssessment)
        .filter(SubjectAssessment.user_id == current_user.id)
        .order_by(SubjectAssessment.created_at.desc())
        .all()
    )
    overall = round(sum(r.percentage for r in rows) / len(rows), 1) if rows else None
    strong = [r.subject_name for r in rows if r.percentage >= 75.0]
    weak = [r.subject_name for r in rows if r.percentage < 60.0]
    suggestions = [
        f"Review core concepts and practice problems for {name} (below 60%)."
        for name in weak
    ]

    return {
        "overall_academic_percentage": overall,
        "strong_subjects": strong,
        "weak_subjects": weak,
        "suggestions": suggestions,
        "items": [
            {
                "id": r.id,
                "subject_name": r.subject_name,
                "department_name": r.department_name,
                "internal_marks": r.internal_marks,
                "external_marks": r.external_marks,
                "total_marks": r.total_marks,
                "max_marks": r.max_marks,
                "percentage": r.percentage,
                "grade": r.grade,
                "academic_year": r.academic_year,
                "semester": r.semester,
            }
            for r in rows
        ],
    }


@router.post("/academic", status_code=201)
def save_academic_mark(
    payload: AcademicMarkRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    total = round(payload.internal_marks + payload.external_marks, 2)
    if total > payload.max_marks:
        raise HTTPException(
            status_code=400,
            detail=f"Total marks ({total}) cannot exceed maximum marks ({payload.max_marks}).",
        )
    pct = round((total / payload.max_marks) * 100, 1)

    row = SubjectAssessment(
        user_id=current_user.id,
        subject_name=payload.subject_name.strip(),
        department_name=payload.department_name.strip(),
        internal_marks=payload.internal_marks,
        external_marks=payload.external_marks,
        total_marks=total,
        max_marks=payload.max_marks,
        percentage=pct,
        grade=payload.grade.strip(),
        academic_year=payload.academic_year.strip(),
        semester=payload.semester.strip(),
    )
    db.add(row)
    if payload.is_custom:
        exists = db.query(AcademicSubject).filter(AcademicSubject.name.ilike(payload.subject_name.strip())).first()
        if not exists:
            db.add(
                AcademicSubject(
                    domain_name=payload.department_name.strip() or "Custom",
                    name=payload.subject_name.strip(),
                    default_max_marks=payload.max_marks,
                    is_custom=True,
                )
            )
    db.commit()
    db.refresh(row)
    return {"id": row.id, "subject_name": row.subject_name, "total_marks": total, "percentage": pct}


@router.delete("/academic/{assessment_id}")
def delete_academic_mark(
    assessment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    row = (
        db.query(SubjectAssessment)
        .filter(SubjectAssessment.id == assessment_id, SubjectAssessment.user_id == current_user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Subject mark record not found.")
    db.delete(row)
    db.commit()
    return {"deleted": True}


@router.get("/career-comparison")
def compare_careers_scores(
    slugs: str = Query(default="data-scientist,ai-engineer,frontend-developer"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    slug_list = [s.strip() for s in slugs.split(",") if s.strip()][:4]
    ev = _gather_user_evidence(db, current_user)
    comparisons = []

    for slug in slug_list:
        prof = db.query(ScoringProfile).filter(ScoringProfile.slug == slug).first()
        if not prof:
            continue
        breakdown = evaluate_user_skills_for_profile(
            prof.required_skills or [],
            prof.preferred_skills or [],
            ev["evidence_blob"],
            ev["claimed_skills"],
        )
        match = compute_skill_match(breakdown, prof.required_weight, prof.preferred_weight)
        readiness = compute_career_readiness(
            technical_score=match["skill_match_score"],
            academic_score=ev["academic_avg"],
            project_count=ev["project_count"],
            experience_count=ev["experience_count"],
            cert_count=ev["cert_count"],
            soft_skill_count=ev["soft_count"],
            weights=prof.readiness_weights,
        )
        comparisons.append(
            {
                "career_slug": prof.slug,
                "career_title": prof.career_title,
                "domain_name": prof.domain_name,
                "skill_match_score": match["skill_match_score"],
                "career_readiness_score": readiness["career_readiness_score"],
                "required_skills": prof.required_skills or [],
                "matching_skills": [b["skill_name"] for b in breakdown if b["status"] == "Found"],
                "missing_skills": [b["skill_name"] for b in breakdown if b["status"] == "Missing"],
                "recommended_duration": "12 Months",
            }
        )

    return {"items": comparisons}


@router.get("/recommendations")
def get_latest_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    latest = (
        db.query(ScoringResult)
        .filter(ScoringResult.user_id == current_user.id)
        .order_by(ScoringResult.created_at.desc())
        .first()
    )
    if not latest:
        return {"career_title": None, "recommendations": []}
    return {"career_title": latest.career_title, "recommendations": latest.recommendations or []}


# --- Administrator Controls ---


@router.post("/admin/domains", status_code=201)
def admin_add_domain(
    payload: AdminDomainRequest,
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    if db.query(AcademicDomain).filter(AcademicDomain.name.ilike(payload.name.strip())).first():
        raise HTTPException(status_code=409, detail="Domain already exists.")
    row = AcademicDomain(name=payload.name.strip(), description=payload.description.strip(), skills=payload.skills)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "name": row.name}


@router.post("/admin/subjects", status_code=201)
def admin_add_subject(
    payload: AdminSubjectRequest,
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    row = AcademicSubject(
        department_id=payload.department_id,
        domain_name=payload.domain_name.strip(),
        name=payload.name.strip(),
        default_max_marks=payload.default_max_marks,
        is_custom=False,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "name": row.name}


@router.post("/admin/profiles", status_code=201)
def admin_upsert_profile(
    payload: AdminProfileRequest,
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    slug = payload.slug.strip().lower().replace(" ", "-")
    prof = db.query(ScoringProfile).filter(ScoringProfile.slug == slug).first()
    if prof:
        prof.career_title = payload.career_title.strip()
        prof.domain_name = payload.domain_name.strip()
        prof.required_skills = payload.required_skills
        prof.preferred_skills = payload.preferred_skills
        prof.required_weight = payload.required_weight
        prof.preferred_weight = payload.preferred_weight
    else:
        prof = ScoringProfile(
            slug=slug,
            career_title=payload.career_title.strip(),
            domain_name=payload.domain_name.strip(),
            required_skills=payload.required_skills,
            preferred_skills=payload.preferred_skills,
            required_weight=payload.required_weight,
            preferred_weight=payload.preferred_weight,
        )
        db.add(prof)
    db.commit()
    db.refresh(prof)
    return _serialize_profile(prof)
