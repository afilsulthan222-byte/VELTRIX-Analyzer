# VELTRIX Agentic AI Architecture (LangGraph)

## Shared-State Workflow (`backend/app/workflows/career_graph.py`)

```text
User Input (Resume + Job Description)
        │
        ▼
[1] Resume Intelligence Agent   ── extracts sections, skills, exact evidence snippets, missing info
        │
        ▼
[2] Job Analysis Agent          ── separates required vs preferred skills & qualifications
        │
        ▼
[3] Skill Gap Analysis Agent    ── classifies Found (1.0) / Unverified (0.5) / Missing (0.0)
        │                          computes 80/20 weighted coverage score + explanations
        ▼
   include_verification?
    ├── Yes → [4] Skill Verification Agent  ── prepares concept questions + practical mini-tasks
    └── No  ────────────────────────────────┐
        │                                   │
        ▼                                   ▼
[5] Career Planning Agent       ── builds weekly roadmap, projects, milestones & demo resources
        │
        ▼
[6] Recommendation Review Agent ── removes unsupported items, notes missing links, checks completeness
        │
   review_status == "needs_revision" (max 1 retry)
    ├── Yes → back to [5] Career Planning Agent
    └── No  → END (Final Results Dashboard)
```

## Deterministic Fallback vs Optional Live LLM
- Controlled by `LLM_PROVIDER` in `backend/.env` (`none` | `openai` | `gemini`).
- When `LLM_PROVIDER=none` or no API key is configured, every agent runs transparent rule-based Python logic (regex header segmentation, boundary-safe synonym dictionary, rubric keyword evaluation, state-machine VELA) and returns `ai_mode: "deterministic_fallback"`.
- If `langgraph` is unavailable in a minimal test environment, `career_graph.py` executes the exact same node functions and conditional edges sequentially with `orchestrator: "sequential_fallback"`.
- Scores measure **skill-evidence coverage**, never a probability of hiring or selection.
- Short skill verification checks provide an **indicative signal**, never professional certification.
