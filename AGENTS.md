# VELTRIX — Project Specification & Rules

## Product Vision
**VELTRIX — Agentic AI-Powered Career Intelligence and Skill Gap Analysis System**
Tagline: *"Beyond Resumes. Towards Real Potential."*

Updated per explicit user approval: uses **LangChain + LangGraph** with a **configurable LLM provider** and an **explicit deterministic offline fallback mode** when no API key is configured.

## Visual Theme
Keep the **light SaaS theme** approved by the user:
- Surfaces: crisp white (`#FFFFFF`) and soft cool grey (`#F4F6F9`)
- Dark contrast blocks (hero, footer, security strip): deep navy (`#07101F`, `#0B1628`, `#12233D`)
- Accents: electric blue (`#1D63ED` / `#2563EB`) and cyan (`#06B6D4` / `#22D3EE`)
- Typography: **Manrope** (headings), **Inter** (body)
- Original `VeltrixLogo` geometric V monogram and original friendly blue robot `VelaMascot`.

## AI & Agentic Architecture
- **Orchestration:** LangGraph shared-state workflow (`backend/app/workflows/career_graph.py`).
- **6 Specialised Workflow Nodes:**
  1. `resume_intelligence` — Parse PDF/DOCX, extract structured sections + evidence snippets.
  2. `job_analysis` — Extract required/preferred skills, qualifications, and experience.
  3. `skill_gap` — Classify skills as `Found`, `Missing`, or `Unverified` with explanations & priorities.
  4. `skill_verification` — Generate technical questions/practical tasks and evaluate answers against explicit criteria.
  5. `career_planning` — Build personalised multi-level roadmap + projects + curated resources.
  6. `recommendation_review` — Verify relevance, flag unsupported claims, request revision if weak.
- **Provider Strategy:** Configurable LLM provider via `.env` (`LLM_PROVIDER=none|openai|gemini`). When no key is set, the app explicitly runs in **Deterministic Fallback Mode** (rule-based parsing, synonym dictionary, 80/20 weighted scoring, state-machine VELA) and clearly labels the mode in API responses and UI.
- **Honesty Rules:** Never fabricate job listings, live URLs, course titles, or user qualifications. Never present a short quiz as certification or a score as a hiring probability.

## Stack
- **Frontend:** React, Vite, JavaScript, Tailwind CSS, React Router, Axios, Recharts
- **Backend:** Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy, SQLite (PostgreSQL-ready URL)
- **AI:** LangChain, LangGraph (with explicit offline fallback mode)
- **Documents:** PyMuPDF (`pymupdf`), `python-docx`
- **Tests:** `pytest`, `httpx`

## Security & Privacy
- Password hashing (Argon2 via `pwdlib`, with safe standard-library PBKDF2 fallback).
- Signed JWT auth tokens, secret read strictly from `.env`.
- Ownership checks on every private DB query (`user_id == current_user.id`).
- Strict PDF/DOCX upload validation (type, extension, size cap, never executed).
- Explicit consent before storing personal data, plus account & resume deletion endpoints.
