"""AGENT 1 — Resume Intelligence Agent.

Parses structured resume data or raw text, preserves exact evidence snippets,
and highlights uncertain/missing sections without inventing qualifications.
"""

from __future__ import annotations

from typing import Any, Dict

from app.core.llm_provider import get_active_ai_mode
from app.services.resume_parser import compute_completion_pct, parse_resume_text_structured


def run_resume_intelligence(state: Dict[str, Any]) -> Dict[str, Any]:
    raw_text = state.get("resume_text") or ""
    resume_data = state.get("resume_data")

    if resume_data:
        # Build combined evidence text from the user's structured resume sections
        proof_parts = []
        for p in resume_data.get("projects") or []:
            proof_parts.append(f"{p.get('title', '')} {p.get('description', '')} {p.get('tech_stack', '')}")
        for e in resume_data.get("experience") or []:
            proof_parts.append(f"{e.get('role', '')} {e.get('company', '')} {e.get('description', '')}")
        for c in resume_data.get("certifications") or []:
            proof_parts.append(f"{c.get('name', '')} {c.get('issuer', '')}")
        proof_text = "\n".join(proof_parts)

        claimed_text = ", ".join(
            (resume_data.get("technical_skills") or []) + (resume_data.get("soft_skills") or [])
        )
        combined_text = "\n".join([resume_data.get("summary", ""), claimed_text, proof_text])
        parsed = parse_resume_text_structured(combined_text)
        # Merge explicitly entered structured skills without inventing any
        explicit_skills = sorted(
            {
                s.strip()
                for s in (resume_data.get("technical_skills") or []) + (resume_data.get("soft_skills") or [])
                if s.strip()
            }
        )
        merged_skills = sorted(set(parsed["technical_skills"]) | set(explicit_skills))
        parsed_proof = parse_resume_text_structured(proof_text)
        result = {
            **resume_data,
            "technical_skills": merged_skills,
            "extracted_evidence": parsed["extracted_evidence"],
            "proof_backed_skills": parsed_proof["technical_skills"],
            "missing_sections": parsed["missing_sections"],
            "recommendations": parsed["recommendations"],
            "completion_pct": compute_completion_pct(resume_data),
        }
    else:
        result = parse_resume_text_structured(raw_text)

    uncertain = sorted(
        set(result.get("technical_skills") or []) - set(result.get("proof_backed_skills") or [])
    )
    return {
        **state,
        "resume_profile": result,
        "uncertain_skills": uncertain,
        "ai_mode": get_active_ai_mode(),
    }
