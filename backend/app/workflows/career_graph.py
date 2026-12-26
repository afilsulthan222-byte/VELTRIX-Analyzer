"""LangGraph multi-agent workflow orchestrating all 6 specialised VELTRIX nodes.

Flow:
  resume_intelligence
    -> job_analysis
    -> skill_gap
    -> (conditional) skill_verification
    -> career_planning
    -> recommendation_review
    -> (conditional loop once if needs_revision) career_planning | END

Gracefully runs the identical shared-state graph in Python if langgraph is not
installed in a minimal test environment.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict

from app.agents.career_planning import run_career_planning
from app.agents.job_analysis import run_job_analysis
from app.agents.recommendation_review import run_recommendation_review
from app.agents.resume_intelligence import run_resume_intelligence
from app.agents.skill_gap import run_skill_gap_analysis
from app.agents.skill_verification import run_skill_verification_node

try:
    from langgraph.graph import END, StateGraph

    _HAS_LANGGRAPH = True
except Exception:  # pragma: no cover - optional runtime fallback
    END = "__end__"
    StateGraph = None
    _HAS_LANGGRAPH = False


class CareerState(TypedDict, total=False):
    resume_text: str
    resume_data: Dict[str, Any]
    job_description: str
    job_requirements: Dict[str, Any]
    include_verification: bool
    resource_catalog: List[Dict[str, Any]]
    resume_profile: Dict[str, Any]
    uncertain_skills: List[str]
    skill_gaps: List[Dict[str, Any]]
    score_summary: Dict[str, Any]
    verification_prompts: List[Dict[str, Any]]
    roadmap_items: List[Dict[str, Any]]
    review_status: str
    review_notes: List[str]
    revision_count: int
    ai_mode: str


def _route_after_gap(state: CareerState) -> str:
    return "skill_verification" if state.get("include_verification") else "career_planning"


def _route_after_review(state: CareerState) -> str:
    if state.get("review_status") == "needs_revision" and int(state.get("revision_count") or 0) < 2:
        return "career_planning"
    return END


def build_career_graph():
    if not _HAS_LANGGRAPH or StateGraph is None:
        return None
    graph = StateGraph(CareerState)
    graph.add_node("resume_intelligence", run_resume_intelligence)
    graph.add_node("job_analysis", run_job_analysis)
    graph.add_node("skill_gap", run_skill_gap_analysis)
    graph.add_node("skill_verification", run_skill_verification_node)
    graph.add_node("career_planning", run_career_planning)
    graph.add_node("recommendation_review", run_recommendation_review)

    graph.set_entry_point("resume_intelligence")
    graph.add_edge("resume_intelligence", "job_analysis")
    graph.add_edge("job_analysis", "skill_gap")
    graph.add_conditional_edges(
        "skill_gap",
        _route_after_gap,
        {"skill_verification": "skill_verification", "career_planning": "career_planning"},
    )
    graph.add_edge("skill_verification", "career_planning")
    graph.add_edge("career_planning", "recommendation_review")
    graph.add_conditional_edges(
        "recommendation_review",
        _route_after_review,
        {"career_planning": "career_planning", END: END},
    )
    return graph.compile()


_COMPILED_GRAPH = build_career_graph()


def run_career_workflow(initial_state: Dict[str, Any]) -> Dict[str, Any]:
    """Execute the LangGraph workflow (or deterministic sequential runner fallback)."""
    state: Dict[str, Any] = {"revision_count": 0, **initial_state}
    if _COMPILED_GRAPH is not None:
        result = _COMPILED_GRAPH.invoke(state)
        result["orchestrator"] = "langgraph"
        return dict(result)

    # Identical state transitions when langgraph package isn't installed
    state = run_resume_intelligence(state)
    state = run_job_analysis(state)
    state = run_skill_gap_analysis(state)
    if state.get("include_verification"):
        state = run_skill_verification_node(state)
    state = run_career_planning(state)
    state = run_recommendation_review(state)
    if state.get("review_status") == "needs_revision" and int(state.get("revision_count") or 0) < 2:
        state = run_career_planning(state)
        state = run_recommendation_review(state)
    state["orchestrator"] = "sequential_fallback"
    return state
