# VELTRIX Folder Structure

```text
velterx ai/
├── AGENTS.md                        # Project rules and phase discipline
├── README.md                        # Setup and overview
├── .gitignore                       # Secret, venv, DB, and build ignores
├── .env.example                     # Safe environment variable template
│
├── docs/
│   ├── ARCHITECTURE.md              # System design & scoring rules
│   ├── FOLDER_STRUCTURE.md          # Directory map & module responsibilities
│   ├── API_CONTRACT.md              # Planned REST endpoints by phase
│   └── DATABASE_SCHEMA.md           # Planned SQLite / SQLAlchemy schema
│
├── backend/                         # Python + FastAPI (built in Phases 3–10)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── api/                     # FastAPI route modules
│   │   ├── core/                    # Single-responsibility Python modules
│   │   │   ├── skill_dictionary.py
│   │   │   ├── resume_processor.py
│   │   │   ├── job_analyzer.py
│   │   │   ├── skill_matcher.py
│   │   │   ├── scoring_engine.py
│   │   │   ├── skill_gap_analyzer.py
│   │   │   ├── career_recommender.py
│   │   │   └── chatbot_engine.py
│   │   ├── data/                    # Curated JSON seeds (resources, templates)
│   │   ├── models/                  # SQLAlchemy ORM models
│   │   ├── schemas/                 # Pydantic request/response models
│   │   └── security/                # Hashing, auth tokens, ownership checks
│   ├── tests/                       # pytest unit & API tests
│   ├── .env.example
│   └── requirements.txt
│
└── frontend/                        # React + Vite + JavaScript + Tailwind
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        ├── assets/                  # Original brand images
        ├── components/              # Navbar, Footer, Button, VeltrixLogo, VelaMascot
        ├── pages/                   # LandingPage, ComingSoonPage (+ future phase pages)
        ├── services/                # apiClient.js (prepared for FastAPI)
        └── styles/                  # variables.css design tokens
```

*(Legacy prototype files from earlier exploration are preserved untouched inside `_legacy_prototype/` and ignored by Git.)*
