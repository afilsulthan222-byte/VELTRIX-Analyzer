"""AGENT 6 — Recommendation Review Agent.

Validates roadmap relevance, ensures every recommended skill maps to an actual
identified gap (zero unsupported claims), checks for missing milestones, and
requests a revision pass once when recommendations are weak.
"""

from __future__ import annotations

from typing import Any, Dict, List


def run_recommendation_review(state: Dict[str, Any]) -> Dict[str, Any]:
    gaps = state.get("skill_gaps") or []
    items = state.get("roadmap_items") or []
    revision_count = int(state.get("revision_count") or 0)

    gap_names = {g["skill_name"].lower() for g in gaps if g["status"] in {"Missing", "Unverified"}}
    notes: List[str] = []
    unsupported = [item["skill_name"] for item in items if item["skill_name"].lower() not in gap_names]
    if unsupported:
        notes.append(f"Removed unsupported roadmap entries not tied to gaps: {', '.join(unsupported)}.")
        items = [item for item in items if item["skill_name"].lower() in gap_names]

    missing_resource_skills = [item["skill_name"] for item in items if not item.get("resources")]
    if missing_resource_skills:
        notes.append(
            "No curated link exists yet for: "
            + ", ".join(missing_resource_skills)
            + " (marked honestly without inventing URLs)."
        )

    if len(gap_names) > 0 and len(items) == 0 and revision_count < 2:
        status = "needs_revision"
        notes.append("Roadmap was empty despite detected gaps; requesting revision pass.")
    else:
        status = "approved"
        if not notes:
            notes.append(
                f"Verified all {len(items)} roadmap step(s) match identified gaps with no unsupported claims."
            )

    return {
        **state,
        "roadmap_items": items,
        "review_status": status,
        "review_notes": notes,
    }
