"""VELTRIX FastAPI Application Entrypoint.

Run locally with:
    cd backend
    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, careers, features, jobs, profile, project_roadmap, resumes, scoring, skills
from app.core.config import get_settings
from app.core.llm_provider import get_active_ai_mode
from app.database.seed import seed_initial_data
from app.database.session import SessionLocal, init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description=(
        "Agentic AI-Powered Career Intelligence & Skill Gap Analysis System. "
        "Uses a LangGraph 6-agent workflow with an explicit deterministic fallback "
        "mode when no LLM API key is configured."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(resumes.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")
app.include_router(skills.router, prefix="/api")
app.include_router(features.roadmap_router, prefix="/api")
app.include_router(features.resources_router, prefix="/api")
app.include_router(features.progress_router, prefix="/api")
app.include_router(features.chat_router, prefix="/api")
app.include_router(features.dashboard_router, prefix="/api")
app.include_router(project_roadmap.router, prefix="/api")
app.include_router(careers.router, prefix="/api")
app.include_router(careers.users_career_router, prefix="/api")
app.include_router(scoring.router, prefix="/api")


@app.get("/api/health", tags=["Health"])
def health_check() -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.version,
        "ai_mode": get_active_ai_mode(),
    }
