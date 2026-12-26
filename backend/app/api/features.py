"""Learning Roadmap, Resources, Progress, VELA Chat & Dashboard summary routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from typing import Any, Dict, List, Optional

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.entities import (
    AssessmentResult,
    Career,
    CareerMonth,
    CareerTask,
    Certification,
    ChatMessage,
    ChatSession,
    Education,
    Experience,
    JobMatch,
    LearningResource,
    LearningRoadmap,
    ProgressRecord,
    Project,
    Resume,
    RoadmapPhase,
    ScoringResult,
    Skill,
    SkillGap,
    SubjectAssessment,
    User,
    UserCareerProgress,
    UserCareerSelection,
    UserProfile,
)
from app.schemas.schemas import ChatRequest, ProgressLogRequest, RoadmapToggleRequest
from app.services.vela_engine import process_vela_message

roadmap_router = APIRouter(prefix="/roadmap", tags=["Roadmap"])
resources_router = APIRouter(prefix="/resources", tags=["Resources"])
progress_router = APIRouter(prefix="/progress", tags=["Progress"])
chat_router = APIRouter(prefix="/chat", tags=["VELA Chat"])
dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@roadmap_router.get("")
def get_roadmaps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    rows = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.updated_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "target_role": r.target_role,
            "items": r.items or [],
            "review_status": r.review_status,
            "review_notes": r.review_notes or [],
            "ai_mode": r.ai_mode,
            "updated_at": r.updated_at,
        }
        for r in rows
    ]


@roadmap_router.put("/toggle")
def toggle_roadmap_item(
    payload: RoadmapToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == payload.roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    items = list(roadmap.items or [])
    matched_skill = None
    for item in items:
        if item.get("id") == payload.item_id:
            item["completed"] = payload.completed
            matched_skill = item.get("skill_name")
            break
    if matched_skill is None:
        raise HTTPException(status_code=404, detail="Roadmap step not found.")

    roadmap.items = items
    flag_modified(roadmap, "items")
    if payload.completed:
        db.add(
            ProgressRecord(
                user_id=current_user.id,
                event_type="roadmap_step",
                title=f"Completed roadmap week: {matched_skill}",
                detail=f"Marked completed in {roadmap.title}.",
                metric_value=100.0,
            )
        )
    db.commit()
    db.refresh(roadmap)
    return {"id": roadmap.id, "items": roadmap.items}


@resources_router.get("")
def list_resources(
    topic: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    resource_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    query = db.query(LearningResource)
    if topic and topic.strip():
        query = query.filter(LearningResource.topic.ilike(f"%{topic.strip()}%"))
    if difficulty and difficulty.strip():
        query = query.filter(LearningResource.difficulty.ilike(difficulty.strip()))
    if resource_type and resource_type.strip():
        query = query.filter(LearningResource.resource_type.ilike(resource_type.strip()))
    rows = query.order_by(LearningResource.topic.asc()).all()
    return {
        "items": [
            {
                "id": r.id,
                "title": r.title,
                "provider": r.provider,
                "topic": r.topic,
                "difficulty": r.difficulty,
                "duration": r.duration,
                "resource_type": r.resource_type,
                "url": r.url,
                "url_verified": r.url_verified,
                "is_demo_catalogue": r.is_demo_catalogue,
                "recommendation_reason": r.recommendation_reason,
            }
            for r in rows
        ],
        "note": (
            "Curated demo catalogue: documentation links are official roots; YouTube links are "
            "search queries so zero video URLs or course claims are fabricated."
        ),
    }


@progress_router.get("")
def get_progress(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    records = (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == current_user.id)
        .order_by(ProgressRecord.created_at.desc())
        .limit(40)
        .all()
    )
    assessments = (
        db.query(AssessmentResult)
        .filter(AssessmentResult.user_id == current_user.id)
        .order_by(AssessmentResult.created_at.desc())
        .limit(20)
        .all()
    )
    matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.asc())
        .limit(12)
        .all()
    )
    roadmaps = db.query(LearningRoadmap).filter(LearningRoadmap.user_id == current_user.id).all()
    total_steps = sum(len(r.items or []) for r in roadmaps)
    completed_steps = sum(1 for r in roadmaps for item in (r.items or []) if item.get("completed"))

    return {
        "summary": {
            "total_roadmap_steps": total_steps,
            "completed_roadmap_steps": completed_steps,
            "assessments_completed": len(assessments),
            "analyses_run": len(matches),
        },
        "readiness_history": [
            {
                "label": m.job_title[:18],
                "score": m.compatibility_score or 0,
                "date": m.created_at.strftime("%b %d"),
            }
            for m in matches
            if m.compatibility_score is not None
        ],
        "timeline": [
            {
                "id": rec.id,
                "event_type": rec.event_type,
                "title": rec.title,
                "detail": rec.detail,
                "metric_value": rec.metric_value,
                "created_at": rec.created_at,
            }
            for rec in records
        ],
    }


@progress_router.post("")
def log_progress(
    payload: ProgressLogRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    row = ProgressRecord(
        user_id=current_user.id,
        event_type=payload.event_type,
        title=payload.title.strip(),
        detail=payload.detail.strip(),
        metric_value=payload.metric_value,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "title": row.title, "event_type": row.event_type}


@chat_router.post("/public")
def chat_public_with_vela(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Stateless Python FSM endpoint for visitors who have not signed in yet."""
    message = str(payload.get("message") or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    current_state = str(payload.get("state") or "welcome")
    collected_data = payload.get("collected_data") if isinstance(payload.get("collected_data"), dict) else {}

    reply, next_state, updated_data, ready_to_save, mode, nav_to, highlight, actions = process_vela_message(
        current_state, collected_data, message, {"career_catalog": []}
    )
    if ready_to_save:
        reply = (
            "Please **sign in or create a free account** so I can securely save your resume draft "
            "to the database (I never store personal details without an authenticated account)."
        )
        nav_to = "/register"
        highlight = "Create Account"

    return {
        "session_id": None,
        "reply": reply,
        "state": next_state,
        "collected_data": updated_data,
        "saved_resume_id": None,
        "mode": mode,
        "navigate_to": nav_to,
        "highlight_label": highlight,
        "actions": actions,
    }


@chat_router.post("")
def chat_with_vela(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    session = None
    if payload.session_id:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.id == payload.session_id, ChatSession.user_id == current_user.id)
            .first()
        )
    if session is None:
        session = (
            db.query(ChatSession)
            .filter(ChatSession.user_id == current_user.id)
            .order_by(ChatSession.updated_at.desc())
            .first()
        )
    if session is None:
        session = ChatSession(user_id=current_user.id, current_state="welcome", collected_data={})
        db.add(session)
        db.flush()

    if payload.consent_to_save is not None:
        session.consent_to_save = payload.consent_to_save

    # Gather real user context from database without inventing anything
    user_skills = sorted({s.name for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()})
    missing_gaps = [
        g.skill_name
        for g in db.query(SkillGap)
        .filter(SkillGap.user_id == current_user.id, SkillGap.status == "Missing")
        .order_by(SkillGap.priority.asc())
        .limit(6)
        .all()
    ]
    unverified_gaps = [
        g.skill_name
        for g in db.query(SkillGap)
        .filter(SkillGap.user_id == current_user.id, SkillGap.status == "Unverified")
        .order_by(SkillGap.priority.asc())
        .limit(6)
        .all()
    ]
    career_catalog = [
        {
            "id": c.id,
            "slug": c.slug,
            "title": c.title,
            "category": c.category,
            "difficulty": c.difficulty,
            "description": c.description,
            "required_skills": c.required_skills or [],
        }
        for c in db.query(Career).all()
    ]

    # Resolve user's active career and current incomplete month for VELA coaching
    active_career_ctx = None
    sel = (
        db.query(UserCareerSelection)
        .filter(UserCareerSelection.user_id == current_user.id)
        .order_by(UserCareerSelection.is_primary.desc(), UserCareerSelection.created_at.asc())
        .first()
    )
    if sel:
        ac = db.query(Career).filter(Career.id == sel.career_id).first()
        if ac:
            done_ids = {
                r.task_id
                for r in db.query(UserCareerProgress)
                .filter(
                    UserCareerProgress.user_id == current_user.id,
                    UserCareerProgress.career_id == ac.id,
                    UserCareerProgress.is_completed.is_(True),
                )
                .all()
            }
            curr_month = ac.months[0] if ac.months else None
            pending_objs = []
            total_tasks = 0
            done_tasks = 0
            for m in ac.months:
                total_tasks += len(m.tasks)
                done_tasks += sum(1 for t in m.tasks if t.id in done_ids)
                if curr_month == ac.months[0] or any(t.id not in done_ids for t in m.tasks):
                    if any(t.id not in done_ids for t in m.tasks) and not pending_objs:
                        curr_month = m
                        pending_objs = [{"id": t.id, "task_name": t.task_name} for t in m.tasks if t.id not in done_ids]
            months_map = {
                m.month_number: {
                    "title": m.title,
                    "topics": [tp.topic_name for tp in m.topics],
                    "tasks": [tk.task_name for tk in m.tasks],
                }
                for m in ac.months
            }
            active_career_ctx = {
                "id": ac.id,
                "slug": ac.slug,
                "title": ac.title,
                "current_month": curr_month.month_number if curr_month else 1,
                "month_title": curr_month.title if curr_month else "",
                "pending_tasks": [p["task_name"] for p in pending_objs],
                "pending_task_objs": pending_objs,
                "months_map": months_map,
                "projects": [p.project_name for p in ac.projects],
                "progress_pct": round((done_tasks / total_tasks) * 100) if total_tasks else 0,
            }

    from app.api.careers import RecommendationRequest, recommend_careers

    recs_resp = recommend_careers(RecommendationRequest(), current_user=current_user, db=db)

    latest_sr = (
        db.query(ScoringResult)
        .filter(ScoringResult.user_id == current_user.id)
        .order_by(ScoringResult.created_at.desc())
        .first()
    )
    latest_scoring_ctx = (
        {
            "career_title": latest_sr.career_title,
            "skill_match_score": latest_sr.skill_match_score,
            "career_readiness_score": latest_sr.career_readiness_score,
            "formula_note": latest_sr.formula_note,
            "skill_breakdown": latest_sr.skill_breakdown or [],
            "recommendations": latest_sr.recommendations or [],
        }
        if latest_sr
        else None
    )

    acad_rows = db.query(SubjectAssessment).filter(SubjectAssessment.user_id == current_user.id).all()
    academic_ctx = None
    if acad_rows:
        sorted_acad = sorted(acad_rows, key=lambda x: x.percentage, reverse=True)
        academic_ctx = {
            "overall": round(sum(r.percentage for r in acad_rows) / len(acad_rows), 1),
            "strongest": {"subject_name": sorted_acad[0].subject_name, "percentage": sorted_acad[0].percentage},
            "weakest": {"subject_name": sorted_acad[-1].subject_name, "percentage": sorted_acad[-1].percentage},
        }

    user_context = {
        "skills": user_skills,
        "missing_gaps": missing_gaps,
        "unverified_gaps": unverified_gaps,
        "top_gaps": missing_gaps + unverified_gaps,
        "career_catalog": career_catalog,
        "active_career": active_career_ctx,
        "career_recommendations": recs_resp.get("recommendations", []),
        "latest_scoring": latest_scoring_ctx,
        "academic_summary": academic_ctx,
    }

    db.add(ChatMessage(session_id=session.id, sender="user", content=payload.message.strip(), mode="user"))

    reply, next_state, updated_data, ready_to_save, mode, nav_to, highlight, actions = process_vela_message(
        session.current_state,
        session.collected_data or {},
        payload.message,
        user_context,
    )

    # Persist primary career selection when user switches career via VELA
    if updated_data.get("selected_career_id"):
        sel_cid = int(updated_data.pop("selected_career_id"))
        db.query(UserCareerSelection).filter(UserCareerSelection.user_id == current_user.id).update({"is_primary": False})
        existing_sel = (
            db.query(UserCareerSelection)
            .filter(UserCareerSelection.user_id == current_user.id, UserCareerSelection.career_id == sel_cid)
            .first()
        )
        if existing_sel:
            existing_sel.is_primary = True
        else:
            db.add(UserCareerSelection(user_id=current_user.id, career_id=sel_cid, is_primary=True))

    # Persist confirmed task completion triggered via VELA
    if updated_data.get("confirmed_task_id"):
        tid = int(updated_data.pop("confirmed_task_id"))
        t_obj = db.query(CareerTask).filter(CareerTask.id == tid).first()
        if t_obj:
            from app.api.careers import _upsert_task_progress

            _upsert_task_progress(db, current_user, t_obj, True)

    saved_resume_id = None
    if ready_to_save:
        target_role = str(updated_data.get("career_interests") or updated_data.get("target_role") or "Career Profile")
        tech_list = list(updated_data.get("technical_skills") or [])
        lang_list = list(updated_data.get("programming_languages") or [])
        merged_skills = sorted({s for s in tech_list + lang_list if s})

        summary_bits = [f"Aspiring {target_role}"]
        if updated_data.get("qualification"):
            summary_bits.append(f"studying {updated_data['qualification']}")
        if updated_data.get("college"):
            summary_bits.append(f"at {updated_data['college']}")

        resume = Resume(
            user_id=current_user.id,
            title=f"VELA Draft — {target_role}"[:120],
            source="builder",
            summary=" ".join(summary_bits) + ".",
            personal_info={
                "full_name": str(updated_data.get("full_name") or current_user.full_name),
                "email": str(updated_data.get("email") or current_user.email),
                "phone": str(updated_data.get("phone") or ""),
            },
            completion_pct=0,
            ai_mode=mode,
        )
        db.add(resume)
        db.flush()

        if updated_data.get("college") or updated_data.get("qualification"):
            resume.educations.append(
                Education(
                    institution=str(updated_data.get("college") or ""),
                    degree=str(updated_data.get("qualification") or ""),
                    field_of_study=str(updated_data.get("department") or ""),
                    end_year=str(updated_data.get("graduation_year") or ""),
                )
            )
        for sk in merged_skills:
            resume.skills.append(Skill(user_id=current_user.id, name=str(sk), skill_type="technical", has_evidence=False))
        if updated_data.get("projects"):
            resume.projects.append(Project(title="Project", description=str(updated_data["projects"])))
        if updated_data.get("internships"):
            resume.experiences.append(Experience(role="Internship", description=str(updated_data["internships"])))
        if updated_data.get("experience"):
            resume.experiences.append(Experience(role="Experience", description=str(updated_data["experience"])))
        if updated_data.get("certifications"):
            resume.certifications.append(Certification(name=str(updated_data["certifications"])[:180]))

        # Compute completion honestly from populated blocks
        filled = sum(
            [
                bool(resume.personal_info.get("email")),
                bool(resume.summary),
                bool(resume.educations),
                bool(resume.skills),
                bool(resume.projects),
                bool(resume.experiences),
                bool(resume.certifications),
            ]
        )
        resume.completion_pct = round(filled / 7 * 100)
        saved_resume_id = resume.id

        # Also update user's profile with newly collected academic details
        profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
        if profile:
            if updated_data.get("college"):
                profile.college = str(updated_data["college"])
            if updated_data.get("qualification"):
                profile.degree = str(updated_data["qualification"])
            if updated_data.get("graduation_year"):
                profile.graduation_year = str(updated_data["graduation_year"])
            if updated_data.get("career_interests"):
                profile.target_role = str(updated_data["career_interests"])

        db.add(
            ProgressRecord(
                user_id=current_user.id,
                event_type="resume_updated",
                title="Created resume draft via VELA",
                detail="Review and edit all 14 collected fields in Resume Builder.",
                metric_value=float(resume.completion_pct),
            )
        )

    session.current_state = next_state
    session.collected_data = updated_data
    flag_modified(session, "collected_data")
    db.add(ChatMessage(session_id=session.id, sender="vela", content=reply, mode=mode))
    db.commit()

    return {
        "session_id": session.id,
        "reply": reply,
        "state": next_state,
        "saved_resume_id": saved_resume_id,
        "mode": mode,
        "navigate_to": nav_to,
        "highlight_label": highlight,
        "actions": actions,
    }


@chat_router.delete("/clear")
def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    sessions = db.query(ChatSession).filter(ChatSession.user_id == current_user.id).all()
    for s in sessions:
        db.delete(s)
    db.commit()
    return {"cleared": True}


@chat_router.get("/history")
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    session = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .first()
    )
    if not session:
        return {"session_id": None, "state": "welcome", "messages": []}
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return {
        "session_id": session.id,
        "state": session.current_state,
        "messages": [
            {"id": m.id, "sender": m.sender, "content": m.content, "mode": m.mode, "created_at": m.created_at}
            for m in msgs
        ],
    }


@dashboard_router.get("/summary")
def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.updated_at.desc())
        .first()
    )
    latest_match = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .first()
    )
    gaps = (
        db.query(SkillGap).filter(SkillGap.job_match_id == latest_match.id).all()
        if latest_match
        else []
    )
    roadmaps = db.query(LearningRoadmap).filter(LearningRoadmap.user_id == current_user.id).all()
    total_steps = sum(len(r.items or []) for r in roadmaps)
    completed_steps = sum(1 for r in roadmaps for item in (r.items or []) if item.get("completed"))
    activities = (
        db.query(ProgressRecord)
        .filter(ProgressRecord.user_id == current_user.id)
        .order_by(ProgressRecord.created_at.desc())
        .limit(6)
        .all()
    )

    found_count = sum(1 for g in gaps if g.status == "Found")
    unverified_count = sum(1 for g in gaps if g.status == "Unverified")
    missing_count = sum(1 for g in gaps if g.status == "Missing")

    proj_phases = db.query(RoadmapPhase).all()
    proj_total_tasks = sum(len(p.tasks) for p in proj_phases)
    proj_done_tasks = sum(1 for p in proj_phases for t in p.tasks if t.is_completed)
    proj_pct = round((proj_done_tasks / proj_total_tasks) * 100) if proj_total_tasks else 0

    return {
        "welcome_name": current_user.full_name,
        "resume_completion_pct": latest_resume.completion_pct if latest_resume else 0,
        "latest_resume_title": latest_resume.title if latest_resume else None,
        "extracted_skills": [s.name for s in latest_resume.skills] if latest_resume else [],
        "compatibility_score": latest_match.compatibility_score if latest_match else None,
        "latest_job_title": latest_match.job_title if latest_match else None,
        "gap_counts": {
            "found": found_count,
            "unverified": unverified_count,
            "missing": missing_count,
        },
        "top_gaps": [
            {"skill_name": g.skill_name, "status": g.status, "skill_group": g.skill_group}
            for g in sorted(gaps, key=lambda x: x.priority)[:5]
        ],
        "roadmap_progress": {
            "completed": completed_steps,
            "total": total_steps,
        },
        "project_roadmap": {
            "completed_tasks": proj_done_tasks,
            "total_tasks": proj_total_tasks,
            "progress_pct": proj_pct,
        },
        "recent_activities": [
            {"id": a.id, "title": a.title, "event_type": a.event_type, "created_at": a.created_at}
            for a in activities
        ],
    }
