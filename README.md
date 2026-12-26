<<<<<<< HEAD

=======
# VELTRIX — Agentic AI-Powered Career Intelligence & Skill Gap Analysis System

> *"Beyond Resumes. Towards Real Potential."*

Full-stack career intelligence platform built with **React + Vite + JavaScript + Tailwind CSS + Axios + Recharts** on the frontend and **Python + FastAPI + SQLAlchemy + SQLite + LangGraph** on the backend.

Includes an explicit **Deterministic Fallback Mode** so the complete application works locally without any paid LLM API key.

## Architecture Overview
- **Frontend (`frontend/`):** Landing page, Auth (Register with consent, Login, Logout, Profile & Account Deletion), Dashboard (Recharts), Resume Builder (editable + live preview + PDF print download), Resume Analyser (PDF/DOCX upload + evidence snippets), Job Discovery (sample role templates clearly labelled + paste custom JD), Skill Gap Analyser + Skill Verification checks, Learning Roadmap + Curated Catalogue, Career Progress Tracker, and floating **VELA Career Companion**.
- **Backend (`backend/app/`):**
  - `core/` — config, password hashing/JWT, skill dictionary, optional LLM provider factory
  - `database/` — SQLAlchemy session + idempotent seed (labelled sample roles + demo catalogue)
  - `models/` — 18 relational ORM entities (Users, Profiles, Resumes, Skills, Education, Projects, Experience, Certifications, JobDescriptions, JobMatches, SkillGaps, Assessments, AssessmentResults, LearningResources, LearningRoadmaps, ProgressRecords, ChatSessions, ChatMessages)
  - `services/` — PyMuPDF/python-docx parser, 80/20 scoring engine, VELA state machine
  - `agents/` — 6 independently testable nodes (`resume_intelligence`, `job_analysis`, `skill_gap`, `skill_verification`, `career_planning`, `recommendation_review`)
  - `workflows/career_graph.py` — LangGraph `StateGraph` with conditional verification branch & review/revision loop
  - `api/` — Protected REST endpoints with ownership checks & Swagger UI (`/docs`)

## Exact Windows Setup & Run Commands

### 1. Frontend Setup & Run
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

Build production bundle:
```powershell
cd frontend
npm run build
```

### 2. Backend Setup & Run (requires Python 3.11+)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```
- API root health check: `http://localhost:8000/api/health`
- Interactive Swagger UI: `http://localhost:8000/docs`

### 3. Optional LLM Provider Configuration
Edit `backend/.env`:
- `LLM_PROVIDER=none` (default) → explicit `deterministic_fallback` mode, zero keys needed.
- `LLM_PROVIDER=openai` + `OPENAI_API_KEY=...` → enables OpenAI via LangChain.
- `LLM_PROVIDER=gemini` + `GEMINI_API_KEY=...` → enables Gemini via LangChain.

Never commit `.env` to Git.

### 4. Automated Backend Tests (pytest)
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
```

### 5. Git & GitHub Setup
```powershell
git init
git add .
git commit -m "Initial VELTRIX full-stack platform"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## Documentation
- [AI & LangGraph Architecture](docs/AI_ARCHITECTURE.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Folder Structure](docs/FOLDER_STRUCTURE.md)
- [API Contract](docs/API_CONTRACT.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [Project Rules](AGENTS.md)
>>>>>>> 897880d (VELTRIX Multi-Career Intelligence & 12-Month Roadmap System)
