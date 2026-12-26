"""AGENT 4 — Skill Verification Agent.

Generates technical questions + practical mini-tasks for a skill and evaluates
user responses using explicit rubric criteria. Never claims a short quiz is
professional certification.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.core.llm_provider import get_active_ai_mode, get_chat_model
from app.core.skill_dictionary import get_skill_meta


def generate_verification_prompt(skill_name: str) -> Dict[str, Any]:
    meta = get_skill_meta(skill_name)
    canonical = str(meta["canonical"])
    keywords = list(meta["keywords"])  # type: ignore[arg-type]
    question = str(meta["question"])
    practical_task = (
        f"Mini-task: Outline a 3-step implementation or debugging approach using {canonical} "
        "in a student project (include input, processing, and how you would test it)."
    )
    criteria = [
        f"Explains core {canonical} concepts clearly in your own words.",
        f"References practical usage or key terms such as: {', '.join(keywords[:5])}.",
        "Includes a concrete example or reasoning step (not a one-line guess).",
    ]
    return {
        "skill_name": canonical,
        "question": question,
        "practical_task": practical_task,
        "criteria": criteria,
        "ai_mode": get_active_ai_mode(),
    }


def evaluate_verification_answer(skill_name: str, user_answer: str) -> Dict[str, Any]:
    meta = get_skill_meta(skill_name)
    canonical = str(meta["canonical"])
    keywords = [str(k).lower() for k in meta["keywords"]]  # type: ignore[union-attr]
    answer_lower = user_answer.strip().lower()
    word_count = len(user_answer.split())

    matched = [kw for kw in keywords if kw in answer_lower]
    concept_score = (len(matched) / max(1, min(4, len(keywords)))) * 70
    depth_score = min(30.0, (word_count / 35.0) * 30.0)
    score = round(min(100.0, concept_score + depth_score), 1)

    if score >= 70:
        level = "Indicative: Strong Foundations"
    elif score >= 45:
        level = "Indicative: Developing"
    else:
        level = "Indicative: Needs Practice"

    feedback = (
        f"Matched {len(matched)} core rubric concept(s) ({', '.join(matched) if matched else 'none detected'}) "
        f"with {word_count} words of explanation."
    )
    if len(matched) < 3:
        missing_hint = [kw for kw in keywords if kw not in matched][:3]
        feedback += f" Consider strengthening your answer by explaining: {', '.join(missing_hint)}."

    mode = get_active_ai_mode()
    model = get_chat_model()
    if model is not None:
        try:  # pragma: no cover - optional LLM enhancement
            res = model.invoke(
                f"Give 2 concise sentences of constructive feedback on this student answer for {canonical}. "
                f"Answer: {user_answer[:1200]}. Rubric concepts: {', '.join(keywords)}."
            )
            feedback = f"{feedback} Review note: {getattr(res, 'content', str(res)).strip()}"
        except Exception:
            mode = "deterministic_fallback"

    return {
        "score": score,
        "indicative_level": level,
        "feedback": feedback,
        "uncertainty_note": (
            "This short self-check provides an indicative signal only — it is NOT a "
            "proctored exam or professional certification."
        ),
        "ai_mode": mode,
    }


def run_skill_verification_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Workflow node that prepares verification questions for priority Unverified/Missing skills."""
    gaps = state.get("skill_gaps") or []
    targets = [g["skill_name"] for g in gaps if g["status"] in {"Unverified", "Missing"}][:3]
    prompts = [generate_verification_prompt(name) for name in targets]
    return {**state, "verification_prompts": prompts}
