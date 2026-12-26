"""AGENT 2 — Job Analysis Agent.

Extracts required skills, preferred skills, and qualification requirements from
a job description using deterministic heading segmentation + synonym dictionary
matching (with optional LLM enhancement when configured).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from app.core.llm_provider import get_active_ai_mode
from app.core.skill_dictionary import detect_skills_in_text

PREFERRED_HEADER = re.compile(
    r"(preferred|nice[\s-]to[\s-]have|bonus|good\s+to\s+have|plus|optional)\s*(skills|qualifications)?",
    re.I,
)
REQUIRED_HEADER = re.compile(
    r"(required|must[\s-]have|core|essential|minimum|key\s+skills|responsibilities|requirements)",
    re.I,
)
QUAL_HEADER = re.compile(r"(qualifications?|education|eligibility|degree)", re.I)


def extract_job_requirements(description: str) -> Dict[str, Any]:
    required_lines: List[str] = []
    preferred_lines: List[str] = []
    qual_lines: List[str] = []
    bucket = "required"

    for raw_line in description.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if len(line) <= 65 and PREFERRED_HEADER.search(line):
            bucket = "preferred"
            continue
        if len(line) <= 65 and QUAL_HEADER.search(line):
            bucket = "qualifications"
            continue
        if len(line) <= 65 and REQUIRED_HEADER.search(line):
            bucket = "required"
            continue

        # Handle inline hints such as "Docker is a plus"
        if re.search(r"\b(nice to have|preferred|bonus|a plus|optional)\b", line, re.I):
            preferred_lines.append(line)
        elif bucket == "preferred":
            preferred_lines.append(line)
        elif bucket == "qualifications":
            qual_lines.append(line)
        else:
            required_lines.append(line)

    req_detected = sorted(detect_skills_in_text("\n".join(required_lines)).keys())
    pref_detected = sorted(
        set(detect_skills_in_text("\n".join(preferred_lines)).keys()) - set(req_detected)
    )

    # Fallback if no heading split produced required skills
    if not req_detected and not pref_detected:
        req_detected = sorted(detect_skills_in_text(description).keys())

    return {
        "required_skills": req_detected,
        "preferred_skills": pref_detected,
        "qualifications": qual_lines[:6],
    }


def run_job_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    if state.get("job_requirements"):
        return {**state, "ai_mode": get_active_ai_mode()}

    description = state.get("job_description") or ""
    extracted = extract_job_requirements(description)
    return {
        **state,
        "job_requirements": extracted,
        "ai_mode": get_active_ai_mode(),
    }
