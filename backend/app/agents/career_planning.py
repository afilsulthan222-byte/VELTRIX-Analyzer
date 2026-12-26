"""AGENT 5 — Career Planning Agent.

Builds a structured multi-week learning roadmap connected directly to Missing
and Unverified skill gaps, including Beginner/Intermediate/Advanced levels,
practical project suggestions, assessment milestones, and curated resource IDs.
"""

from __future__ import annotations

from typing import Any, Dict, List


def run_career_planning(state: Dict[str, Any]) -> Dict[str, Any]:
    gaps: List[Dict[str, Any]] = state.get("skill_gaps") or []
    catalog: List[Dict[str, Any]] = state.get("resource_catalog") or []
    revision_count = int(state.get("revision_count") or 0)

    actionable = [g for g in gaps if g["status"] in {"Missing", "Unverified"}]
    if revision_count > 0:
        # On revision pass, widen resource matching and ensure explicit milestones exist
        actionable.sort(key=lambda g: (0 if g["skill_group"] == "required" else 1, g["priority"]))

    items: List[Dict[str, Any]] = []
    for idx, gap in enumerate(actionable, start=1):
        skill = gap["skill_name"]
        level = (
            "Beginner"
            if gap["status"] == "Missing"
            else "Intermediate" if gap["skill_group"] == "required" else "Advanced"
        )
        est_hours = "6–8 hrs" if level == "Beginner" else "4–6 hrs"
        matched_resources = [
            {
                "id": r["id"],
                "title": r["title"],
                "provider": r["provider"],
                "difficulty": r["difficulty"],
                "resource_type": r["resource_type"],
                "url": r["url"],
                "url_verified": r["url_verified"],
                "is_demo_catalogue": r["is_demo_catalogue"],
            }
            for r in catalog
            if r["topic"].lower() == skill.lower()
        ]
        items.append(
            {
                "id": f"week-{idx}-{skill.lower().replace(' ', '-')}",
                "week": idx,
                "skill_name": skill,
                "skill_group": gap["skill_group"],
                "gap_status": gap["status"],
                "level": level,
                "estimated_time": est_hours,
                "goal": (
                    f"Learn core {skill} fundamentals and build a small runnable example."
                    if gap["status"] == "Missing"
                    else f"Prove hands-on {skill} ability by adding documented project evidence."
                ),
                "practical_project": (
                    f"Build a focused mini-feature using {skill} and commit it with a short README."
                ),
                "assessment_milestone": f"Complete the VELTRIX Skill Verification check for {skill}.",
                "resources": matched_resources,
                "completed": False,
            }
        )

    return {
        **state,
        "roadmap_items": items,
        "revision_count": revision_count + 1,
    }
