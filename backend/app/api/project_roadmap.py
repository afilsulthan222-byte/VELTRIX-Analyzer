"""Interactive 12-Phase Project Roadmap REST API (persisted in SQLite)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import RoadmapPhase, RoadmapTask

router = APIRouter(prefix="/project-roadmap", tags=["12-Phase Project Roadmap"])


class TaskToggleRequest(BaseModel):
    is_completed: bool


class PhaseBlockRequest(BaseModel):
    is_blocked: bool


def _compute_phase_status(phase: RoadmapPhase) -> tuple[str, int, int, int]:
    total = len(phase.tasks)
    done = sum(1 for t in phase.tasks if t.is_completed)
    pct = round((done / total) * 100) if total > 0 else 0
    if phase.is_blocked:
        status = "BLOCKED"
    elif total > 0 and done == total:
        status = "DONE"
    elif done > 0:
        status = "IN PROGRESS"
    else:
        status = "NEXT" if phase.status == "NEXT" else "PLANNED"
    return status, pct, done, total


def _serialize_phase(phase: RoadmapPhase, all_numbers: List[int]) -> Dict[str, Any]:
    status, pct, done, total = _compute_phase_status(phase)
    # Persist derived status so DB queries stay accurate
    if phase.status != status:
        phase.status = status
    idx = all_numbers.index(phase.phase_number) if phase.phase_number in all_numbers else -1
    prev_num = all_numbers[idx - 1] if idx > 0 else None
    next_num = all_numbers[idx + 1] if 0 <= idx < len(all_numbers) - 1 else None
    return {
        "id": phase.id,
        "phase_number": phase.phase_number,
        "title": phase.title,
        "description": phase.description,
        "objectives": phase.objectives or [],
        "technologies": phase.technologies or [],
        "dependencies": phase.dependencies or [],
        "deliverables": phase.deliverables or [],
        "status": status,
        "is_blocked": phase.is_blocked,
        "progress_pct": pct,
        "completed_tasks": done,
        "total_tasks": total,
        "previous_phase": prev_num,
        "next_phase": next_num,
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "is_completed": t.is_completed,
                "sort_order": t.sort_order,
            }
            for t in phase.tasks
        ],
    }


@router.get("")
def list_roadmap_phases(
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    phases = db.query(RoadmapPhase).order_by(RoadmapPhase.phase_number.asc()).all()
    all_nums = [p.phase_number for p in phases]
    serialized = [_serialize_phase(p, all_nums) for p in phases]
    db.commit()

    total_tasks = sum(p["total_tasks"] for p in serialized)
    completed_tasks = sum(p["completed_tasks"] for p in serialized)
    overall_pct = round((completed_tasks / total_tasks) * 100) if total_tasks else 0

    counts = {
        "ALL": len(serialized),
        "DONE": sum(1 for p in serialized if p["status"] == "DONE"),
        "IN PROGRESS": sum(1 for p in serialized if p["status"] == "IN PROGRESS"),
        "NEXT": sum(1 for p in serialized if p["status"] == "NEXT"),
        "PLANNED": sum(1 for p in serialized if p["status"] == "PLANNED"),
        "BLOCKED": sum(1 for p in serialized if p["status"] == "BLOCKED"),
    }

    if status and status.upper() not in {"ALL", "ALL PHASES"}:
        target = status.upper()
        if target == "COMPLETED":
            target = "DONE"
        if target == "PLANNED":
            serialized = [p for p in serialized if p["status"] in {"PLANNED", "NEXT"}]
        else:
            serialized = [p for p in serialized if p["status"] == target]

    return {
        "overall_progress_pct": overall_pct,
        "completed_tasks": completed_tasks,
        "total_tasks": total_tasks,
        "counts": counts,
        "phases": serialized,
    }


@router.get("/{phase_number}")
def get_roadmap_phase(phase_number: int, db: Session = Depends(get_db)) -> Dict[str, Any]:
    phases = db.query(RoadmapPhase).order_by(RoadmapPhase.phase_number.asc()).all()
    all_nums = [p.phase_number for p in phases]
    phase = next((p for p in phases if p.phase_number == phase_number), None)
    if not phase:
        raise HTTPException(status_code=404, detail="Roadmap phase not found.")
    data = _serialize_phase(phase, all_nums)
    db.commit()
    return data


@router.put("/tasks/{task_id}")
def toggle_roadmap_task(
    task_id: int,
    payload: TaskToggleRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    task = db.query(RoadmapTask).filter(RoadmapTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Roadmap task not found.")
    task.is_completed = payload.is_completed
    db.flush()

    phases = db.query(RoadmapPhase).order_by(RoadmapPhase.phase_number.asc()).all()
    all_nums = [p.phase_number for p in phases]
    phase = next(p for p in phases if p.id == task.phase_id)
    phase_data = _serialize_phase(phase, all_nums)
    # Recompute NEXT pointer if needed: first PLANNED phase after latest DONE/IN PROGRESS
    db.commit()
    return phase_data


@router.put("/{phase_number}/blocked")
def set_phase_blocked(
    phase_number: int,
    payload: PhaseBlockRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    phases = db.query(RoadmapPhase).order_by(RoadmapPhase.phase_number.asc()).all()
    all_nums = [p.phase_number for p in phases]
    phase = next((p for p in phases if p.phase_number == phase_number), None)
    if not phase:
        raise HTTPException(status_code=404, detail="Roadmap phase not found.")
    phase.is_blocked = payload.is_blocked
    data = _serialize_phase(phase, all_nums)
    db.commit()
    return data
