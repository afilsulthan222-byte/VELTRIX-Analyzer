"""AGENT 3 — Skill Gap Analysis Agent.

Compares resume skill evidence against job requirements and classifies every
skill as Found (evidence exists), Unverified (claimed without project/experience
evidence), or Missing (no evidence detected in submitted profile).
Never treats an absent resume keyword as absolute proof a user lacks the skill.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.core.skill_dictionary import get_skill_meta
from app.services.scoring import calculate_score


def _normalize_set(items: List[str]) -> set[str]:
    return {get_skill_meta(item)["canonical"].lower() for item in items if item}  # type: ignore[union-attr]


def run_skill_gap_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    profile = state.get("resume_profile") or {}
    reqs = state.get("job_requirements") or {}

    evidence_map: Dict[str, List[str]] = profile.get("extracted_evidence") or {}
    all_skills_norm = _normalize_set(profile.get("technical_skills") or [])
    proof_skills_norm = _normalize_set(profile.get("proof_backed_skills") or [])

    gaps: List[Dict[str, Any]] = []

    def evaluate(skill_list: List[str], group: str) -> None:
        seen = set()
        for raw in skill_list:
            canonical = str(get_skill_meta(raw)["canonical"])
            key = canonical.lower()
            if key in seen:
                continue
            seen.add(key)

            snippets = evidence_map.get(canonical) or []
            if key in proof_skills_norm:
                status = "Found"
                reason = (
                    f"Supporting evidence for {canonical} was detected in your projects, "
                    "experience, or certifications."
                )
                next_step = f"Keep refining how you describe measurable outcomes using {canonical}."
                priority = 4 if group == "required" else 5
            elif key in all_skills_norm or snippets:
                status = "Unverified"
                reason = (
                    f"{canonical} appears in your profile/skills list, but no project, internship, "
                    "or certification evidence was detected to confirm hands-on proficiency."
                )
                next_step = (
                    f"Add a concrete project bullet or complete a short Skill Verification check for {canonical}."
                )
                priority = 2 if group == "required" else 3
            else:
                status = "Missing"
                reason = (
                    f"No mention of {canonical} was found in the submitted resume. "
                    "This does not prove you lack the skill — only that evidence is absent from your profile."
                )
                next_step = (
                    f"If you know {canonical}, add evidence to your resume; otherwise follow the Learning Roadmap."
                )
                priority = 1 if group == "required" else 3

            gaps.append(
                {
                    "skill_name": canonical,
                    "skill_group": group,
                    "status": status,
                    "evidence_snippet": snippets[0] if snippets else "",
                    "reason": reason,
                    "priority": priority,
                    "next_step": next_step,
                }
            )

    evaluate(reqs.get("required_skills") or [], "required")
    evaluate(reqs.get("preferred_skills") or [], "preferred")
    gaps.sort(key=lambda g: (g["priority"], g["skill_name"]))

    score_result = calculate_score(gaps)
    return {
        **state,
        "skill_gaps": gaps,
        "score_summary": score_result,
    }
