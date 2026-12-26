"""Multi-Career Intelligence, 12-Month Roadmap, Progress & Recommendation APIs."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.entities import (
    Career,
    CareerMonth,
    CareerProject,
    CareerTask,
    ProgressRecord,
    Resume,
    Skill,
    User,
    UserCareerProgress,
    UserCareerSelection,
    UserProfile,
    UserProjectProgress,
)

router = APIRouter(prefix="/careers", tags=["Careers & 12-Month Roadmaps"])
users_career_router = APIRouter(prefix="/users/me", tags=["User Career Progress"])


class CareerSelectRequest(BaseModel):
    career_id: int
    is_primary: bool = True


class TaskProgressRequest(BaseModel):
    career_id: int
    month_id: Optional[int] = None
    task_id: Optional[int] = None
    is_completed: bool


class TaskUpdateRequest(BaseModel):
    career_id: Optional[int] = None
    month_id: Optional[int] = None
    is_completed: bool


class ProjectUpdateRequest(BaseModel):
    career_id: Optional[int] = None
    is_completed: bool


class RecommendationRequest(BaseModel):
    interests: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    education: str = ""
    experience_level: str = ""


def _resolve_career(db: Session, career_ref: str) -> Career:
    if career_ref.isdigit():
        c = db.query(Career).filter(Career.id == int(career_ref)).first()
    else:
        c = db.query(Career).filter(Career.slug == career_ref).first()
    if not c:
        raise HTTPException(status_code=404, detail="Career not found.")
    return c


def _serialize_career_card(c: Career) -> Dict[str, Any]:
    return {
        "id": c.id,
        "slug": c.slug,
        "title": c.title,
        "category": c.category,
        "description": c.description,
        "required_skills": c.required_skills or [],
        "programming_languages": c.programming_languages or [],
        "tools_technologies": c.tools_technologies or [],
        "difficulty": c.difficulty,
        "icon": c.icon,
        "estimated_duration": c.estimated_duration,
    }


def _user_task_map(db: Session, user: Optional[User], career_id: int) -> Dict[int, bool]:
    if not user:
        return {}
    rows = (
        db.query(UserCareerProgress)
        .filter(UserCareerProgress.user_id == user.id, UserCareerProgress.career_id == career_id)
        .all()
    )
    return {r.task_id: r.is_completed for r in rows}


def _user_project_map(db: Session, user: Optional[User], career_id: int) -> Dict[int, bool]:
    if not user:
        return {}
    rows = (
        db.query(UserProjectProgress)
        .filter(UserProjectProgress.user_id == user.id, UserProjectProgress.career_id == career_id)
        .all()
    )
    return {r.project_id: r.is_completed for r in rows}


def _serialize_month(month: CareerMonth, task_map: Dict[int, bool], projects: List[CareerProject]) -> Dict[str, Any]:
    tasks_out = [
        {
            "id": t.id,
            "task_name": t.task_name,
            "task_description": t.task_description,
            "sort_order": t.sort_order,
            "is_completed": bool(task_map.get(t.id, False)),
        }
        for t in month.tasks
    ]
    done = sum(1 for t in tasks_out if t["is_completed"])
    total = len(tasks_out)
    pct = round((done / total) * 100) if total else 0

    month_projects = [
        {
            "id": p.id,
            "project_name": p.project_name,
            "description": p.description,
            "difficulty": p.difficulty,
            "is_major": p.is_major,
        }
        for p in projects
        if p.month_id == month.id
    ]

    return {
        "id": month.id,
        "month_number": month.month_number,
        "title": month.title,
        "description": month.description,
        "learning_objectives": month.learning_objectives or [],
        "skills_developed": month.skills_developed or [],
        "tools_to_learn": month.tools_to_learn or [],
        "practical_exercises": month.practical_exercises or [],
        "assignments": month.assignments or [],
        "expected_outcomes": month.expected_outcomes or [],
        "topics": [
            {"id": tp.id, "topic_name": tp.topic_name, "description": tp.description}
            for tp in month.topics
        ],
        "tasks": tasks_out,
        "resources": [
            {
                "id": r.id,
                "title": r.title,
                "resource_url": r.resource_url,
                "resource_type": r.resource_type,
                "provider": r.provider,
            }
            for r in month.resources
        ],
        "projects": month_projects,
        "completed_tasks": done,
        "total_tasks": total,
        "progress_pct": pct,
    }


@router.get("")
def list_careers(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    query = db.query(Career)
    if q and q.strip():
        like = f"%{q.strip()}%"
        query = query.filter(or_(Career.title.ilike(like), Career.description.ilike(like)))
    if category and category.strip() and category.lower() != "all careers":
        query = query.filter(Career.category.ilike(category.strip()))
    if difficulty and difficulty.strip() and difficulty.lower() != "all":
        query = query.filter(Career.difficulty.ilike(difficulty.strip()))

    rows = query.order_by(Career.id.asc()).all()
    categories = sorted({c.category for c in db.query(Career.category).all()})
    return {
        "total": len(rows),
        "categories": categories,
        "items": [_serialize_career_card(c) for c in rows],
    }


@router.post("/recommendations")
def recommend_careers(
    payload: RecommendationRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Deterministic career recommendation based on skills, interests, education, and resume."""
    user_skills: set[str] = {s.strip().lower() for s in payload.skills if s.strip()}
    user_interests = " ".join(payload.interests).lower()
    education = payload.education.lower()

    if current_user:
        db_skills = db.query(Skill).filter(Skill.user_id == current_user.id).all()
        user_skills.update(s.name.lower() for s in db_skills if s.name)
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        if profile:
            if profile.target_role:
                user_interests += f" {profile.target_role.lower()}"
            if profile.degree:
                education += f" {profile.degree.lower()}"
        latest_resume = (
            db.query(Resume)
            .filter(Resume.user_id == current_user.id)
            .order_by(Resume.updated_at.desc())
            .first()
        )
        if latest_resume and latest_resume.summary:
            user_interests += f" {latest_resume.summary.lower()}"

    careers = db.query(Career).order_by(Career.id.asc()).all()
    scored: List[Dict[str, Any]] = []

    for c in careers:
        req = list(c.required_skills or [])
        langs = list(c.programming_languages or [])
        target_tokens = sorted({s for s in req + langs})
        matched = [s for s in target_tokens if s.lower() in user_skills]
        missing = [s for s in target_tokens if s.lower() not in user_skills]

        skill_ratio = (len(matched) / len(target_tokens)) if target_tokens else 0.0
        interest_bonus = 0.0
        if c.title.lower() in user_interests or c.category.lower() in user_interests:
            interest_bonus = 0.20
        elif any(word in user_interests for word in c.title.lower().split() if len(word) > 2):
            interest_bonus = 0.12

        edu_bonus = 0.05 if any(k in education for k in ["cs", "ai", "data", "software", "it", "b.tech", "b.e"]) else 0.0
        match_pct = round(min(100.0, (skill_ratio * 0.75 + interest_bonus + edu_bonus) * 100), 1)

        effort = (
            "Low–Medium (2–4 months focus)"
            if len(missing) <= 3
            else "Medium (5–8 months structured study)"
            if len(missing) <= 7
            else "Full 9–12 month roadmap"
        )
        reason_parts = []
        if matched:
            reason_parts.append(f"Matches {len(matched)} of your existing skills ({', '.join(matched[:4])}).")
        else:
            reason_parts.append("Starter career path — build core skills from Month 1.")
        if interest_bonus > 0:
            reason_parts.append(f"Aligns with your stated interest in {c.category} / {c.title}.")

        scored.append(
            {
                **_serialize_career_card(c),
                "match_percentage": match_pct,
                "matched_skills": matched,
                "missing_skills": missing,
                "learning_effort": effort,
                "explanation": " ".join(reason_parts),
            }
        )

    scored.sort(key=lambda x: (-x["match_percentage"], x["id"]))
    return {
        "based_on_skills": sorted(user_skills),
        "recommendations": scored[:6],
        "all_ranked": scored,
    }


@router.get("/{career_ref}")
def get_career_detail(
    career_ref: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    c = _resolve_career(db, career_ref)
    proj_map = _user_project_map(db, current_user, c.id)
    task_map = _user_task_map(db, current_user, c.id)
    total_tasks = sum(len(m.tasks) for m in c.months)
    done_tasks = sum(1 for m in c.months for t in m.tasks if task_map.get(t.id))
    return {
        **_serialize_career_card(c),
        "overview": c.overview,
        "what_they_do": c.what_they_do,
        "daily_responsibilities": c.daily_responsibilities or [],
        "education_requirements": c.education_requirements,
        "career_opportunities": c.career_opportunities or [],
        "total_months": len(c.months),
        "total_tasks": total_tasks,
        "completed_tasks": done_tasks,
        "progress_pct": round((done_tasks / total_tasks) * 100) if total_tasks else 0,
        "projects": [
            {
                "id": p.id,
                "project_name": p.project_name,
                "description": p.description,
                "difficulty": p.difficulty,
                "is_major": p.is_major,
                "technologies": p.technologies or [],
                "is_completed": bool(proj_map.get(p.id, False)),
            }
            for p in c.projects
        ],
    }


@router.get("/{career_ref}/roadmap")
def get_career_roadmap(
    career_ref: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    c = _resolve_career(db, career_ref)
    task_map = _user_task_map(db, current_user, c.id)
    months_out = [_serialize_month(m, task_map, c.projects) for m in c.months]
    total_tasks = sum(m["total_tasks"] for m in months_out)
    done_tasks = sum(m["completed_tasks"] for m in months_out)
    completed_months = sum(1 for m in months_out if m["total_tasks"] > 0 and m["completed_tasks"] == m["total_tasks"])

    return {
        "career": _serialize_career_card(c),
        "overall_progress_pct": round((done_tasks / total_tasks) * 100) if total_tasks else 0,
        "completed_tasks": done_tasks,
        "total_tasks": total_tasks,
        "completed_months": completed_months,
        "total_months": len(months_out),
        "months": months_out,
    }


@router.get("/{career_ref}/months/{month_number}")
def get_career_month(
    career_ref: str,
    month_number: int,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    c = _resolve_career(db, career_ref)
    month = (
        db.query(CareerMonth)
        .filter(CareerMonth.career_id == c.id, CareerMonth.month_number == month_number)
        .first()
    )
    if not month:
        raise HTTPException(status_code=404, detail="Career month not found.")
    task_map = _user_task_map(db, current_user, c.id)
    return {
        "career": _serialize_career_card(c),
        "month": _serialize_month(month, task_map, c.projects),
    }


@router.get("/{career_ref}/projects")
def get_career_projects(
    career_ref: str,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    c = _resolve_career(db, career_ref)
    proj_map = _user_project_map(db, current_user, c.id)
    return {
        "career": _serialize_career_card(c),
        "projects": [
            {
                "id": p.id,
                "month_id": p.month_id,
                "project_name": p.project_name,
                "description": p.description,
                "skills_required": p.skills_required or [],
                "technologies": p.technologies or [],
                "objectives": p.objectives or [],
                "implementation_tasks": p.implementation_tasks or [],
                "expected_output": p.expected_output,
                "difficulty": p.difficulty,
                "is_major": p.is_major,
                "is_completed": bool(proj_map.get(p.id, False)),
            }
            for p in c.projects
        ],
    }


# --- User-specific Career Selections & Progress ---


@users_career_router.get("/careers")
def get_my_careers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    selections = (
        db.query(UserCareerSelection)
        .filter(UserCareerSelection.user_id == current_user.id)
        .order_by(UserCareerSelection.is_primary.desc(), UserCareerSelection.created_at.asc())
        .all()
    )
    items = []
    for sel in selections:
        c = db.query(Career).filter(Career.id == sel.career_id).first()
        if not c:
            continue
        task_map = _user_task_map(db, current_user, c.id)
        total_tasks = sum(len(m.tasks) for m in c.months)
        done_tasks = sum(1 for m in c.months for t in m.tasks if task_map.get(t.id))
        items.append(
            {
                **_serialize_career_card(c),
                "is_primary": sel.is_primary,
                "completed_tasks": done_tasks,
                "total_tasks": total_tasks,
                "progress_pct": round((done_tasks / total_tasks) * 100) if total_tasks else 0,
            }
        )
    return {"items": items}


@users_career_router.post("/careers")
def select_my_career(
    payload: CareerSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    career = db.query(Career).filter(Career.id == payload.career_id).first()
    if not career:
        raise HTTPException(status_code=404, detail="Career not found.")

    if payload.is_primary:
        db.query(UserCareerSelection).filter(
            UserCareerSelection.user_id == current_user.id
        ).update({"is_primary": False})

    existing = (
        db.query(UserCareerSelection)
        .filter(
            UserCareerSelection.user_id == current_user.id,
            UserCareerSelection.career_id == career.id,
        )
        .first()
    )
    if existing:
        if payload.is_primary:
            existing.is_primary = True
    else:
        db.add(
            UserCareerSelection(
                user_id=current_user.id,
                career_id=career.id,
                is_primary=payload.is_primary,
            )
        )

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if profile and payload.is_primary:
        profile.target_role = career.title

    db.commit()
    return {"career_id": career.id, "slug": career.slug, "title": career.title, "is_primary": payload.is_primary}


@users_career_router.delete("/careers/{career_id}")
def remove_my_career(
    career_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    sel = (
        db.query(UserCareerSelection)
        .filter(UserCareerSelection.user_id == current_user.id, UserCareerSelection.career_id == career_id)
        .first()
    )
    if not sel:
        raise HTTPException(status_code=404, detail="Saved career not found.")
    db.delete(sel)
    db.commit()
    return {"removed": True, "career_id": career_id}


def _upsert_task_progress(
    db: Session,
    user: User,
    task: CareerTask,
    is_completed: bool,
) -> Dict[str, Any]:
    month = db.query(CareerMonth).filter(CareerMonth.id == task.month_id).first()
    if not month:
        raise HTTPException(status_code=404, detail="Career month not found.")

    row = (
        db.query(UserCareerProgress)
        .filter(UserCareerProgress.user_id == user.id, UserCareerProgress.task_id == task.id)
        .first()
    )
    now = datetime.now(timezone.utc) if is_completed else None
    if row:
        row.is_completed = is_completed
        row.completed_at = now
    else:
        db.add(
            UserCareerProgress(
                user_id=user.id,
                career_id=month.career_id,
                month_id=month.id,
                task_id=task.id,
                is_completed=is_completed,
                completed_at=now,
            )
        )

    # Ensure career is tracked in user's selections
    sel = (
        db.query(UserCareerSelection)
        .filter(UserCareerSelection.user_id == user.id, UserCareerSelection.career_id == month.career_id)
        .first()
    )
    if not sel:
        has_primary = (
            db.query(UserCareerSelection)
            .filter(UserCareerSelection.user_id == user.id, UserCareerSelection.is_primary.is_(True))
            .first()
            is not None
        )
        db.add(UserCareerSelection(user_id=user.id, career_id=month.career_id, is_primary=not has_primary))

    if is_completed:
        career = db.query(Career).filter(Career.id == month.career_id).first()
        db.add(
            ProgressRecord(
                user_id=user.id,
                event_type="career_task",
                title=f"{career.title if career else 'Career'} • {task.task_name}",
                detail=f"Completed Month {month.month_number} ({month.title}).",
                metric_value=100.0,
            )
        )

    db.commit()

    # Recompute career and month totals
    task_map = _user_task_map(db, user, month.career_id)
    month_total = len(month.tasks)
    month_done = sum(1 for t in month.tasks if task_map.get(t.id))
    all_months = db.query(CareerMonth).filter(CareerMonth.career_id == month.career_id).all()
    career_total = sum(len(m.tasks) for m in all_months)
    career_done = sum(1 for m in all_months for t in m.tasks if task_map.get(t.id))

    return {
        "task_id": task.id,
        "is_completed": is_completed,
        "month_number": month.month_number,
        "month_completed_tasks": month_done,
        "month_total_tasks": month_total,
        "month_progress_pct": round((month_done / month_total) * 100) if month_total else 0,
        "career_completed_tasks": career_done,
        "career_total_tasks": career_total,
        "career_progress_pct": round((career_done / career_total) * 100) if career_total else 0,
    }


@users_career_router.get("/career-progress")
def get_my_career_progress(
    career_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    q = db.query(UserCareerProgress).filter(UserCareerProgress.user_id == current_user.id)
    if career_id is not None:
        q = q.filter(UserCareerProgress.career_id == career_id)
    rows = q.all()
    return {
        "items": [
            {
                "career_id": r.career_id,
                "month_id": r.month_id,
                "task_id": r.task_id,
                "is_completed": r.is_completed,
                "completed_at": r.completed_at,
            }
            for r in rows
        ]
    }


@users_career_router.post("/career-progress/tasks")
def post_task_progress(
    payload: TaskProgressRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    if not payload.task_id:
        raise HTTPException(status_code=400, detail="task_id is required.")
    task = db.query(CareerTask).filter(CareerTask.id == payload.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Career task not found.")
    return _upsert_task_progress(db, current_user, task, payload.is_completed)


@users_career_router.put("/career-progress/tasks/{task_id}")
def put_task_progress(
    task_id: int,
    payload: TaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    task = db.query(CareerTask).filter(CareerTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Career task not found.")
    return _upsert_task_progress(db, current_user, task, payload.is_completed)


@users_career_router.put("/career-progress/projects/{project_id}")
def put_project_progress(
    project_id: int,
    payload: ProjectUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    project = db.query(CareerProject).filter(CareerProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Career project not found.")
    row = (
        db.query(UserProjectProgress)
        .filter(UserProjectProgress.user_id == current_user.id, UserProjectProgress.project_id == project.id)
        .first()
    )
    now = datetime.now(timezone.utc) if payload.is_completed else None
    if row:
        row.is_completed = payload.is_completed
        row.completed_at = now
    else:
        db.add(
            UserProjectProgress(
                user_id=current_user.id,
                career_id=project.career_id,
                project_id=project.id,
                is_completed=payload.is_completed,
                completed_at=now,
            )
        )
    if payload.is_completed:
        db.add(
            ProgressRecord(
                user_id=current_user.id,
                event_type="career_project",
                title=f"Completed Project: {project.project_name}",
                detail="Marked complete in Project Learning.",
                metric_value=100.0,
            )
        )
    db.commit()
    return {"project_id": project.id, "is_completed": payload.is_completed}


@users_career_router.get("/career-dashboard")
def get_career_dashboard(
    career_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    selections = (
        db.query(UserCareerSelection)
        .filter(UserCareerSelection.user_id == current_user.id)
        .order_by(UserCareerSelection.is_primary.desc(), UserCareerSelection.created_at.asc())
        .all()
    )

    active_career: Optional[Career] = None
    if career_id is not None:
        active_career = db.query(Career).filter(Career.id == career_id).first()
    elif selections:
        active_career = db.query(Career).filter(Career.id == selections[0].career_id).first()
    else:
        active_career = db.query(Career).order_by(Career.id.asc()).first()

    if not active_career:
        raise HTTPException(status_code=404, detail="No careers seeded.")

    task_map = _user_task_map(db, current_user, active_career.id)
    proj_map = _user_project_map(db, current_user, active_career.id)

    monthly_breakdown = []
    completed_months = 0
    current_month_num = 1
    found_incomplete_month = False
    skills_acquired = set()
    skills_remaining = set()

    for m in active_career.months:
        total = len(m.tasks)
        done = sum(1 for t in m.tasks if task_map.get(t.id))
        pct = round((done / total) * 100) if total else 0
        if total > 0 and done == total:
            completed_months += 1
            for sk in m.skills_developed or []:
                skills_acquired.add(sk)
        else:
            if not found_incomplete_month:
                current_month_num = m.month_number
                found_incomplete_month = True
            for sk in m.skills_developed or []:
                skills_remaining.add(sk)
        monthly_breakdown.append(
            {
                "month_number": m.month_number,
                "label": f"M{m.month_number}",
                "title": m.title,
                "completed_tasks": done,
                "total_tasks": total,
                "progress_pct": pct,
            }
        )

    skills_remaining -= skills_acquired
    total_tasks = sum(m["total_tasks"] for m in monthly_breakdown)
    completed_tasks = sum(m["completed_tasks"] for m in monthly_breakdown)
    overall_pct = round((completed_tasks / total_tasks) * 100) if total_tasks else 0

    projects_done = sum(1 for p in active_career.projects if proj_map.get(p.id))
    upcoming = []
    curr_m_obj = next((m for m in active_career.months if m.month_number == current_month_num), None)
    if curr_m_obj:
        upcoming = [t.task_name for t in curr_m_obj.tasks if not task_map.get(t.id)][:5]

    return {
        "career": _serialize_career_card(active_career),
        "current_month": current_month_num,
        "overall_completion_pct": overall_pct,
        "completed_months": completed_months,
        "pending_months": len(active_career.months) - completed_months,
        "completed_tasks": completed_tasks,
        "pending_tasks": total_tasks - completed_tasks,
        "total_tasks": total_tasks,
        "skills_acquired": sorted(skills_acquired),
        "skills_remaining": sorted(skills_remaining),
        "projects_completed": projects_done,
        "total_projects": len(active_career.projects),
        "upcoming_milestones": upcoming,
        "monthly_breakdown": monthly_breakdown,
    }
