"""Transparent evidence-based compatibility scoring engine.

Rules:
- Found = 1.0 (supporting evidence in projects, experience, or certifications)
- Unverified = 0.5 (claimed/listed without supporting project/experience evidence)
- Missing = 0.0 (not detected in the submitted resume)
- Final Score = 0.80 * required_avg + 0.20 * preferred_avg
  (100% weight on the non-empty group; None when both groups are empty.)

Never describes the score as a probability of being hired.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

STATUS_VALUE = {"Found": 1.0, "Unverified": 0.5, "Missing": 0.0}


def calculate_score(gaps: List[Dict[str, Any]]) -> Dict[str, Any]:
    required = [g for g in gaps if g.get("skill_group") == "required"]
    preferred = [g for g in gaps if g.get("skill_group") == "preferred"]

    req_avg: Optional[float] = (
        sum(STATUS_VALUE.get(g["status"], 0.0) for g in required) / len(required)
        if required
        else None
    )
    pref_avg: Optional[float] = (
        sum(STATUS_VALUE.get(g["status"], 0.0) for g in preferred) / len(preferred)
        if preferred
        else None
    )

    if req_avg is not None and pref_avg is not None:
        final = round((0.80 * req_avg + 0.20 * pref_avg) * 100, 1)
        note = f"0.80 × {req_avg * 100:.1f}% (required) + 0.20 × {pref_avg * 100:.1f}% (preferred) = {final:.1f}%"
    elif req_avg is not None:
        final = round(req_avg * 100, 1)
        note = f"Preferred group empty → 100% × {req_avg * 100:.1f}% (required) = {final:.1f}%"
    elif pref_avg is not None:
        final = round(pref_avg * 100, 1)
        note = f"Required group empty → 100% × {pref_avg * 100:.1f}% (preferred) = {final:.1f}%"
    else:
        final = None
        note = "No required or preferred skills detected — no score computed."

    return {
        "compatibility_score": final,
        "required_avg": round(req_avg * 100, 1) if req_avg is not None else None,
        "preferred_avg": round(pref_avg * 100, 1) if pref_avg is not None else None,
        "formula_note": note,
        "disclaimer": (
            "This score measures skill-evidence coverage against the job description "
            "and is never a probability of selection or hiring."
        ),
    }
