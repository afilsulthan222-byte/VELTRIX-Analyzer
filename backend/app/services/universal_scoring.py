"""Universal, Dynamic, Evidence-Based Intelligent Scoring Engine.

Supports:
1. Configurable Required / Preferred weights (default 80% / 20%) with empty-group
   100% fallback and zero-division protection.
2. Evidence-based Found (1.0), Unverified (0.5), Missing (0.0) across ALL academic
   and technical domains (CS, Mechanical, Civil, Electrical, Data/AI, Commerce, etc.).
3. Separate Career Readiness Score (35% technical, 20% academic, 20% projects,
   10% experience, 5% certifications, 10% professional) with proportional weight
   redistribution across applicable dimensions.
4. Roadmap-linked improvement recommendations.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

STATUS_VALUE = {"Found": 1.0, "Unverified": 0.5, "Missing": 0.0}


def compute_skill_match(
    skill_items: List[Dict[str, Any]],
    req_weight: float = 0.80,
    pref_weight: float = 0.20,
) -> Dict[str, Any]:
    required = [s for s in skill_items if s.get("group") == "required" and s.get("included", True)]
    preferred = [s for s in skill_items if s.get("group") == "preferred" and s.get("included", True)]

    req_avg: Optional[float] = (
        sum(STATUS_VALUE.get(s["status"], 0.0) for s in required) / len(required)
        if required
        else None
    )
    pref_avg: Optional[float] = (
        sum(STATUS_VALUE.get(s["status"], 0.0) for s in preferred) / len(preferred)
        if preferred
        else None
    )

    total_w = req_weight + pref_weight
    rw = (req_weight / total_w) if total_w > 0 else 0.80
    pw = (pref_weight / total_w) if total_w > 0 else 0.20

    if req_avg is not None and pref_avg is not None:
        score = round((rw * req_avg + pw * pref_avg) * 100, 1)
        note = f"({rw * 100:.0f}% × {req_avg * 100:.1f}% required) + ({pw * 100:.0f}% × {pref_avg * 100:.1f}% preferred) = {score:.1f}%"
    elif req_avg is not None:
        score = round(req_avg * 100, 1)
        note = f"Preferred group empty → Required counts for 100% × {req_avg * 100:.1f}% = {score:.1f}%"
    elif pref_avg is not None:
        score = round(pref_avg * 100, 1)
        note = f"Required group empty → Preferred counts for 100% × {pref_avg * 100:.1f}% = {score:.1f}%"
    else:
        score = None
        note = "Both required and preferred groups are empty — no score displayed."

    return {
        "skill_match_score": score,
        "required_avg": round(req_avg * 100, 1) if req_avg is not None else None,
        "preferred_avg": round(pref_avg * 100, 1) if pref_avg is not None else None,
        "formula_note": note,
    }


def compute_career_readiness(
    technical_score: Optional[float],
    academic_score: Optional[float],
    project_count: int,
    experience_count: int,
    cert_count: int,
    soft_skill_count: int,
    weights: Optional[Dict[str, float]] = None,
    has_projects_data: bool = True,
    has_experience_data: bool = False,
    has_cert_data: bool = False,
    has_soft_data: bool = False,
) -> Dict[str, Any]:
    """Compute separate Career Readiness Score with proportional weight redistribution."""
    w = weights or {
        "technical_skills": 0.35,
        "academic_knowledge": 0.20,
        "practical_projects": 0.20,
        "experience": 0.10,
        "certifications": 0.05,
        "professional_skills": 0.10,
    }

    dimensions: Dict[str, Optional[float]] = {
        "technical_skills": technical_score,
        "academic_knowledge": academic_score,
        "practical_projects": min(100.0, project_count * 40.0) if (has_projects_data or project_count > 0) else None,
        "experience": min(100.0, experience_count * 50.0) if (has_experience_data or experience_count > 0) else None,
        "certifications": min(100.0, cert_count * 50.0) if (has_cert_data or cert_count > 0) else None,
        "professional_skills": min(100.0, soft_skill_count * 35.0) if (has_soft_data or soft_skill_count > 0) else None,
    }

    applicable = {k: v for k, v in dimensions.items() if v is not None}
    excluded = [k for k, v in dimensions.items() if v is None]

    if not applicable:
        return {
            "career_readiness_score": None,
            "dimensions": dimensions,
            "effective_weights": {},
            "excluded_dimensions": excluded,
            "note": "No applicable readiness evidence supplied yet.",
        }

    weight_sum = sum(w.get(k, 0.0) for k in applicable)
    if weight_sum <= 0:
        weight_sum = float(len(applicable))
        eff_weights = {k: round(1.0 / len(applicable), 4) for k in applicable}
    else:
        eff_weights = {k: round(w.get(k, 0.0) / weight_sum, 4) for k in applicable}

    readiness = round(sum(applicable[k] * eff_weights[k] for k in applicable), 1)
    return {
        "career_readiness_score": readiness,
        "dimensions": {k: (round(v, 1) if v is not None else None) for k, v in dimensions.items()},
        "effective_weights": {k: round(val * 100, 1) for k, val in eff_weights.items()},
        "excluded_dimensions": excluded,
        "note": (
            f"Redistributed weights proportionally across {len(applicable)} applicable dimension(s). "
            "Separate from Job Compatibility and Academic Percentage."
        ),
    }


def evaluate_user_skills_for_profile(
    required_skills: List[str],
    preferred_skills: List[str],
    evidence_text_blob: str,
    claimed_skills: List[str],
    manual_overrides: Optional[Dict[str, Dict[str, str]]] = None,
) -> List[Dict[str, Any]]:
    """Assign Found / Unverified / Missing for any domain skill using evidence & overrides."""
    blob_lower = evidence_text_blob.lower()
    claimed_lower = {s.strip().lower() for s in claimed_skills if s.strip()}
    overrides = {k.lower(): v for k, v in (manual_overrides or {}).items()}
    results: List[Dict[str, Any]] = []

    def assess(skill_list: List[str], group: str) -> None:
        seen = set()
        for raw in skill_list:
            name = raw.strip()
            key = name.lower()
            if not name or key in seen:
                continue
            seen.add(key)

            override = overrides.get(key)
            if override and override.get("status") in STATUS_VALUE:
                status = override["status"]
                evidence = override.get("evidence", "") or ("User-submitted supporting evidence" if status == "Found" else "")
                reason = f"Updated by user input ({status})."
            elif key in blob_lower:
                status = "Found"
                evidence = f"Supporting context for '{name}' detected in your projects, experience, or academic records."
                reason = "Credible supporting evidence exists."
            elif key in claimed_lower:
                status = "Unverified"
                evidence = ""
                reason = f"'{name}' is listed in your profile without project, internship, or practical proof yet."
            else:
                status = "Missing"
                evidence = ""
                reason = f"No evidence of '{name}' was found in your submitted profile."

            results.append(
                {
                    "skill_name": name,
                    "group": group,
                    "status": status,
                    "score_value": STATUS_VALUE[status],
                    "evidence": evidence,
                    "reason": reason,
                    "included": True,
                }
            )

    assess(required_skills, "required")
    assess(preferred_skills, "preferred")
    return results
