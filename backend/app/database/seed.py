"""Seed clearly labelled sample job templates and curated demo learning resources.

Never invents live vacancies, fake application links, or fabricated video URLs.
All external resource URLs point only to verified official documentation roots or
explicit YouTube search pages and are flagged with is_demo_catalogue=True.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.entities import JobDescription, LearningResource, RoadmapPhase, RoadmapTask

SAMPLE_JOBS = [
    {
        "title": "Junior Python / FastAPI Backend Intern",
        "company": "Sample Role Template (Not a live vacancy)",
        "location": "Bengaluru / Remote",
        "experience_level": "Intern / Fresher",
        "description": (
            "Required Skills:\n"
            "- Python programming and clean REST API development with FastAPI\n"
            "- SQL databases (SQLite or PostgreSQL) and schema design\n"
            "- Git version control and collaborative workflows\n"
            "Preferred Skills:\n"
            "- Automated testing with pytest\n"
            "- Docker container basics and Linux command line\n"
            "Qualifications:\n"
            "- Pursuing or completed B.Tech / B.E. in CSE, AI & DS, or related field"
        ),
        "required_skills": ["Python", "FastAPI", "SQL", "REST APIs", "Git"],
        "preferred_skills": ["Testing", "Docker", "Linux"],
        "qualifications": ["B.Tech / B.E. in CSE, AI & DS, or related field"],
        "application_url": None,
        "is_sample": True,
    },
    {
        "title": "Frontend React Developer Intern",
        "company": "Sample Role Template (Not a live vacancy)",
        "location": "Hyderabad / Remote",
        "experience_level": "Intern / Fresher",
        "description": (
            "Required Skills:\n"
            "- React, JavaScript (ES6+), HTML, and CSS\n"
            "- Responsive styling with Tailwind CSS\n"
            "- Consuming REST APIs and using Git\n"
            "Preferred Skills:\n"
            "- TypeScript fundamentals\n"
            "- Unit testing and accessibility basics\n"
            "Qualifications:\n"
            "- Portfolio of web projects demonstrating UI craftsmanship"
        ),
        "required_skills": ["React", "JavaScript", "HTML", "CSS", "Tailwind CSS", "REST APIs", "Git"],
        "preferred_skills": ["TypeScript", "Testing"],
        "qualifications": ["Portfolio of responsive web projects"],
        "application_url": None,
        "is_sample": True,
    },
    {
        "title": "AI / Data Science Intern",
        "company": "Sample Role Template (Not a live vacancy)",
        "location": "Pune / Hybrid",
        "experience_level": "Intern / Fresher",
        "description": (
            "Required Skills:\n"
            "- Python, Pandas, and SQL for data cleaning and analysis\n"
            "- Machine Learning fundamentals and model evaluation\n"
            "- Data Structures & Algorithms problem solving\n"
            "Preferred Skills:\n"
            "- LangChain / LangGraph workflow concepts\n"
            "- FastAPI for serving models or APIs\n"
            "Qualifications:\n"
            "- Third or fourth year B.Tech in AI & DS or Computer Science"
        ),
        "required_skills": ["Python", "Pandas", "SQL", "Machine Learning", "Data Structures & Algorithms"],
        "preferred_skills": ["LangChain", "FastAPI", "Git"],
        "qualifications": ["B.Tech in AI & DS or Computer Science"],
        "application_url": None,
        "is_sample": True,
    },
    {
        "title": "Full-Stack Software Engineer Trainee",
        "company": "Sample Role Template (Not a live vacancy)",
        "location": "Remote",
        "experience_level": "Fresher (0-1 yrs)",
        "description": (
            "Required Skills:\n"
            "- JavaScript, React, Python, SQL, and REST APIs\n"
            "- Git version control and clear Communication skills\n"
            "Preferred Skills:\n"
            "- Docker, Testing, and Linux basics\n"
            "Qualifications:\n"
            "- Strong full-stack capstone or internship project"
        ),
        "required_skills": ["JavaScript", "React", "Python", "SQL", "REST APIs", "Git", "Communication"],
        "preferred_skills": ["Docker", "Testing", "Linux"],
        "qualifications": ["Full-stack capstone or internship project"],
        "application_url": None,
        "is_sample": True,
    },
]

DEMO_RESOURCES = [
    ("Python Official Tutorial", "Python Software Foundation", "Python", "Beginner", "Self-paced", "Docs", "https://docs.python.org/3/tutorial/", True, "Core syntax, data structures, and modules straight from the official docs."),
    ("Python Projects Search", "YouTube (Search Query)", "Python", "Intermediate", "Varies", "YouTube", "https://www.youtube.com/results?search_query=python+beginner+project+tutorial", False, "Curated search query to browse hands-on Python tutorials without fabricated links."),
    ("FastAPI Official Tutorial", "Tiangolo / FastAPI Docs", "FastAPI", "Beginner", "Self-paced", "Docs", "https://fastapi.tiangolo.com/tutorial/", True, "Step-by-step guide to Pydantic validation, routes, and OpenAPI Swagger UI."),
    ("FastAPI Crash Course Search", "YouTube (Search Query)", "FastAPI", "Beginner", "Varies", "YouTube", "https://www.youtube.com/results?search_query=fastapi+full+course+tutorial", False, "Search query for video walkthroughs covering FastAPI fundamentals."),
    ("React Official Quick Start", "Meta / React Docs", "React", "Beginner", "Self-paced", "Docs", "https://react.dev/learn", True, "Modern hooks, component state, and data flow from the official React team."),
    ("JavaScript Guide (MDN)", "Mozilla MDN", "JavaScript", "Beginner", "Self-paced", "Docs", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", True, "Authoritative reference covering ES6+, promises, async/await, and DOM APIs."),
    ("Tailwind CSS Docs", "Tailwind Labs", "Tailwind CSS", "Beginner", "Self-paced", "Docs", "https://tailwindcss.com/docs", True, "Responsive layout utilities and theme configuration reference."),
    ("PostgreSQL / SQL Tutorial", "PostgreSQL Global Dev Group", "SQL", "Beginner", "Self-paced", "Docs", "https://www.postgresql.org/docs/current/tutorial.html", True, "Joins, aggregations, schemas, and query fundamentals."),
    ("Pro Git Book (Official)", "git-scm.com", "Git", "Beginner", "Self-paced", "Docs", "https://git-scm.com/doc", True, "Branching, commits, pull requests, and conflict resolution."),
    ("Docker Get Started Guide", "Docker Inc.", "Docker", "Beginner", "Self-paced", "Docs", "https://docs.docker.com/get-started/", True, "Images, containers, Dockerfiles, and local reproducible environments."),
    ("pytest Official Documentation", "pytest-dev", "Testing", "Intermediate", "Self-paced", "Docs", "https://docs.pytest.org/en/stable/", True, "Writing clean unit and API integration tests in Python."),
    ("Pandas User Guide", "NumFOCUS / Pandas", "Pandas", "Beginner", "Self-paced", "Docs", "https://pandas.pydata.org/docs/user_guide/index.html", True, "Data cleaning, missing value handling, and exploratory analysis."),
    ("scikit-learn User Guide", "scikit-learn", "Machine Learning", "Intermediate", "Self-paced", "Docs", "https://scikit-learn.org/stable/user_guide.html", True, "Supervised learning, evaluation metrics, and cross-validation."),
    ("LangGraph Concepts Docs", "LangChain Docs", "LangChain", "Intermediate", "Self-paced", "Docs", "https://langchain-ai.github.io/langgraph/", True, "Stateful multi-step graphs, conditional edges, and workflow orchestration."),
    ("TypeScript Handbook", "Microsoft TypeScript", "TypeScript", "Intermediate", "Self-paced", "Docs", "https://www.typescriptlang.org/docs/handbook/intro.html", True, "Static typing, interfaces, and safe JS migration patterns."),
    ("Linux CLI Basics Search", "YouTube (Search Query)", "Linux", "Beginner", "Varies", "YouTube", "https://www.youtube.com/results?search_query=linux+command+line+basics+tutorial", False, "Search query for shell, logs, and process-inspection tutorials."),
    ("DSA Practice Search", "YouTube (Search Query)", "Data Structures & Algorithms", "Intermediate", "Varies", "YouTube", "https://www.youtube.com/results?search_query=data+structures+and+algorithms+python", False, "Search query covering arrays, hash maps, trees, and complexity analysis."),
    ("REST API Design Reference", "MDN HTTP Overview", "REST APIs", "Beginner", "Self-paced", "Docs", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods", True, "HTTP verbs, idempotency, and standard response status codes."),
]


def seed_initial_data(db: Session) -> None:
    """Populate sample role templates and demo learning resources idempotently."""
    if db.query(JobDescription).filter(JobDescription.is_sample.is_(True)).count() == 0:
        for job in SAMPLE_JOBS:
            db.add(JobDescription(**job))

    if db.query(LearningResource).count() == 0:
        for title, provider, topic, diff, dur, rtype, url, verified, reason in DEMO_RESOURCES:
            db.add(
                LearningResource(
                    title=title,
                    provider=provider,
                    topic=topic,
                    difficulty=diff,
                    duration=dur,
                    resource_type=rtype,
                    url=url,
                    url_verified=verified,
                    is_demo_catalogue=True,
                    recommendation_reason=reason,
                )
            )

    if db.query(RoadmapPhase).count() == 0:
        for spec in ROADMAP_PHASES_SEED:
            phase = RoadmapPhase(
                phase_number=spec["phase_number"],
                title=spec["title"],
                description=spec["description"],
                objectives=spec["objectives"],
                technologies=spec["technologies"],
                dependencies=spec["dependencies"],
                deliverables=spec["deliverables"],
                status=spec["status"],
                is_blocked=False,
            )
            db.add(phase)
            db.flush()
            for idx, (task_title, done) in enumerate(spec["tasks"]):
                db.add(
                    RoadmapTask(
                        phase_id=phase.id,
                        title=task_title,
                        is_completed=done,
                        sort_order=idx,
                    )
                )
    db.commit()

    from app.data.careers_data import seed_careers
    from app.data.universal_seed import seed_universal_scoring

    seed_careers(db)
    seed_universal_scoring(db)


ROADMAP_PHASES_SEED = [
    {
        "phase_number": 1,
        "title": "Architecture & Folder Structure",
        "description": "Define modular frontend/backend architecture, database entities, security rules, and clear separation of responsibilities.",
        "objectives": ["Establish clean frontend and backend folders", "Document REST API contract and DB schema", "Set up .env templates and .gitignore"],
        "technologies": ["Markdown", "FastAPI layout", "React/Vite layout"],
        "dependencies": ["None"],
        "deliverables": ["docs/ARCHITECTURE.md", "docs/FOLDER_STRUCTURE.md", "docs/API_CONTRACT.md", "docs/DATABASE_SCHEMA.md"],
        "status": "DONE",
        "tasks": [
            ("Inspect workspace and archive legacy prototype safely", True),
            ("Create clean frontend/ and backend/app/ structure", True),
            ("Document system architecture, API contract, and DB schema", True),
            ("Add .gitignore and secret-free .env.example templates", True),
        ],
    },
    {
        "phase_number": 2,
        "title": "React Setup & Landing Page",
        "description": "Build the responsive React + Vite + JavaScript + Tailwind CSS frontend with VELTRIX branding, design tokens, and interactive scoring preview.",
        "objectives": ["Preserve navy/blue/cyan/white SaaS aesthetic", "Build reusable Navbar, Footer, Logo, and VELA SVG", "Create interactive 80/20 Scoring Formula Demo"],
        "technologies": ["React 19", "Vite 6", "JavaScript", "Tailwind CSS v4", "React Router"],
        "dependencies": ["Phase 1"],
        "deliverables": ["Responsive Landing Page", "VeltrixLogo & VelaMascot SVGs", "Interactive ScoringSimulator"],
        "status": "DONE",
        "tasks": [
            ("Configure Vite, Tailwind CSS, Manrope & Inter fonts", True),
            ("Build Landing Page hero, capabilities, evidence & security strips", True),
            ("Add interactive illustrative Scoring Formula Demo", True),
            ("Wire responsive navigation and footer routes", True),
        ],
    },
    {
        "phase_number": 3,
        "title": "FastAPI Backend & Health Endpoint",
        "description": "Configure the Python FastAPI server, Pydantic settings, CORS rules, automatic .env loading, and live /api/health connectivity check.",
        "objectives": ["Stand up FastAPI app factory with lifespan seeding", "Expose /api/health with active mode indicator", "Verify Vite proxy connection from frontend"],
        "technologies": ["Python 3.15", "FastAPI", "Uvicorn", "Pydantic v2", "python-dotenv"],
        "dependencies": ["Phase 1"],
        "deliverables": ["backend/app/main.py", "GET /api/health", "Swagger UI at /docs"],
        "status": "DONE",
        "tasks": [
            ("Create backend virtual environment and install dependencies", True),
            ("Configure automatic .env loading and CORS origins", True),
            ("Expose GET /api/health and verify via Vite proxy", True),
        ],
    },
    {
        "phase_number": 4,
        "title": "Database, Authentication & Profile",
        "description": "Persist users, profiles, and domain models in SQLite via SQLAlchemy with Argon2 password hashing, JWT tokens, consent, and account deletion.",
        "objectives": ["Create relational ORM schema with foreign-key cascades", "Secure register/login/me/account-delete routes", "Protect private frontend routes with AuthContext"],
        "technologies": ["SQLAlchemy 2", "SQLite", "pwdlib (Argon2)", "PyJWT", "Axios"],
        "dependencies": ["Phase 3"],
        "deliverables": ["SQLite database initialization", "Auth & Profile REST APIs", "ProtectedRoute & ProfilePage"],
        "status": "DONE",
        "tasks": [
            ("Enable SQLite PRAGMA foreign_keys=ON and create all ORM tables", True),
            ("Implement Argon2 password hashing and JWT verification", True),
            ("Build register (with consent), login, profile, and account deletion", True),
            ("Connect AuthContext and ProtectedRoute on frontend", True),
        ],
    },
    {
        "phase_number": 5,
        "title": "Resume Builder",
        "description": "Guided resume authoring across personal details, summary, education, skills, projects, internships/experience, certifications, and achievements with live preview & PDF download.",
        "objectives": ["Provide editable multi-section forms", "Persist drafts per user in SQLite", "Render clean printable PDF resume preview"],
        "technologies": ["React", "FastAPI", "SQLAlchemy", "Print CSS"],
        "dependencies": ["Phase 4"],
        "deliverables": ["ResumeBuilderPage.jsx", "POST /api/resumes/build", "PDF print export"],
        "status": "DONE",
        "tasks": [
            ("Build forms for personal info, summary, skills & achievements", True),
            ("Support add/edit/delete for education, projects, experience & certs", True),
            ("Render real-time professional resume preview", True),
            ("Persist saved resumes to SQLite and support PDF download", True),
        ],
    },
    {
        "phase_number": 6,
        "title": "Resume Upload & Processing",
        "description": "Secure PDF and DOCX upload validation, text extraction via PyMuPDF and python-docx, section parsing, and evidence snippet extraction.",
        "objectives": ["Validate extension, size cap, and readable text", "Extract skills with supporting evidence snippets", "Store parsed metadata safely per user"],
        "technologies": ["PyMuPDF", "python-docx", "Regex", "FastAPI UploadFile"],
        "dependencies": ["Phase 4"],
        "deliverables": ["resume_parser.py", "POST /api/resumes/upload", "ResumeAnalyserPage.jsx"],
        "status": "DONE",
        "tasks": [
            ("Validate .pdf/.docx extensions and stream-bounded 5 MB limit", True),
            ("Extract text cleanly and warn on empty/scanned PDFs", True),
            ("Parse sections, skill evidence snippets & missing info", True),
            ("Allow inspecting and deleting uploaded resumes", True),
        ],
    },
    {
        "phase_number": 7,
        "title": "Job Analysis & Matching",
        "description": "Analyze pasted job descriptions or clearly labelled sample role templates, separate required vs preferred skills, and compare against resume evidence.",
        "objectives": ["Extract required, preferred skills & qualifications", "Never invent live job vacancies or URLs", "Support searching and filtering saved roles"],
        "technologies": ["Skill Dictionary", "Regex", "FastAPI", "React"],
        "dependencies": ["Phase 5", "Phase 6"],
        "deliverables": ["job_analysis.py", "GET /api/jobs & POST /api/jobs/analyse", "JobsPage.jsx"],
        "status": "DONE",
        "tasks": [
            ("Seed clearly labelled sample role templates (no fake links)", True),
            ("Parse custom pasted JDs into required/preferred skills", True),
            ("Build search/filter UI and direct compare shortcut", True),
        ],
    },
    {
        "phase_number": 8,
        "title": "Skill Gaps & Scoring",
        "description": "Classify every required and preferred skill as Found (1.0), Unverified (0.5), or Missing (0.0), explain each classification, and compute transparent 80/20 compatibility scores.",
        "objectives": ["Provide transparent step-by-step score breakdown", "Offer indicative skill verification questions & rubric checks", "Orchestrate workflow through shared-state graph"],
        "technologies": ["scoring.py", "skill_gap.py", "skill_verification.py", "LangGraph/Fallback"],
        "dependencies": ["Phase 7"],
        "deliverables": ["POST /api/skills/gap-analysis", "POST /api/skills/verify", "SkillGapPage.jsx"],
        "status": "DONE",
        "tasks": [
            ("Implement Found / Unverified / Missing evidence classifier", True),
            ("Implement 80% required + 20% preferred transparent formula", True),
            ("Add skill verification question generator and rubric evaluator", True),
            ("Display score card, evidence snippets & review notes", True),
        ],
    },
    {
        "phase_number": 9,
        "title": "Learning Recommendations",
        "description": "Generate personalized multi-week learning roadmaps linked directly to missing and unverified skills, paired with a curated docs/YouTube-search catalogue and completion tracking.",
        "objectives": ["Map gaps to Beginner/Intermediate/Advanced milestones", "Track completion status persistently in SQLite", "Mark official docs vs search links honestly"],
        "technologies": ["career_planning.py", "SQLite JSON", "React"],
        "dependencies": ["Phase 8"],
        "deliverables": ["GET /api/roadmap & PUT /api/roadmap/toggle", "GET /api/resources", "RoadmapPage.jsx"],
        "status": "DONE",
        "tasks": [
            ("Generate weekly roadmap with goals, projects & assessment milestones", True),
            ("Seed honest curated resource catalogue (docs + YouTube searches)", True),
            ("Persist checkbox completion toggles and log progress events", True),
        ],
    },
    {
        "phase_number": 10,
        "title": "VELA Chatbot",
        "description": "Transparent Python finite-state machine career companion mounted globally on the right side with guided navigation, 14-field resume intake & edit, skill coaching, and career Q&A.",
        "objectives": ["Run fully offline without paid AI APIs", "Guide navigation to any VELTRIX page automatically", "Collect, edit & persist resume intake data with consent"],
        "technologies": ["Python FSM", "React Context", "FastAPI Chat API"],
        "dependencies": ["Phase 4", "Phase 5", "Phase 8"],
        "deliverables": ["vela_engine.py", "POST /api/chat & /api/chat/public", "Global VelaPanel.jsx"],
        "status": "DONE",
        "tasks": [
            ("Implement transparent Python FSM with 14-field resume intake & editing", True),
            ("Add guided navigation intents returning real route actions", True),
            ("Add skill coaching, career Q&A, minimize/maximize & clear chat", True),
            ("Mount VELA globally with persisted DB history for logged-in users", True),
        ],
    },
    {
        "phase_number": 11,
        "title": "Dashboard Integration",
        "description": "Connect real user data across Dashboard KPIs, Recharts visualizations, skill gap counts, roadmap progress, recent activity, and career progress timeline.",
        "objectives": ["Eliminate hardcoded dashboard numbers", "Reflect updates immediately after resume/analysis changes", "Surface live 12-phase roadmap progress"],
        "technologies": ["Recharts", "Axios", "FastAPI Summary API"],
        "dependencies": ["Phase 5", "Phase 8", "Phase 9", "Phase 10"],
        "deliverables": ["GET /api/dashboard/summary", "DashboardPage.jsx", "ProgressPage.jsx"],
        "status": "DONE",
        "tasks": [
            ("Connect KPI cards to live DB resume, match & roadmap counts", True),
            ("Render Recharts skill evidence breakdown and score trend", True),
            ("Integrate live 12-phase project roadmap progress card", True),
        ],
    },
    {
        "phase_number": 12,
        "title": "Testing & Documentation",
        "description": "Verify API endpoints, auth isolation, file validation, VELA FSM transitions, roadmap persistence, frontend production build, and live browser workflows.",
        "objectives": ["Run automated pytest suite across backend features", "Verify production frontend build and bundle splitting", "Complete accurate setup, API & architecture docs"],
        "technologies": ["pytest", "FastAPI TestClient", "Vite Build", "Browser E2E"],
        "dependencies": ["Phase 1–11"],
        "deliverables": ["backend/tests/test_api.py", "README.md", "docs/*.md"],
        "status": "IN PROGRESS",
        "tasks": [
            ("Add pytest coverage for auth, isolation, upload, gaps & scoring", True),
            ("Add pytest coverage for VELA FSM, nav intents & 12-phase roadmap", False),
            ("Run full live browser E2E verification across all pages", False),
            ("Verify README and documentation reflect final tested state", True),
        ],
    },
]

