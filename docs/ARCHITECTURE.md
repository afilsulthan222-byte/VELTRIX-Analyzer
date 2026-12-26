# VELTRIX Architecture

## 1. High-Level Diagram

```text
Browser (React + Vite + JavaScript + Tailwind + React Router)
   |
   |  REST JSON / Multipart Upload (VITE_API_BASE_URL)
   v
FastAPI Backend (Pydantic validation, auth & ownership checks)
   |
   +-- backend/app/core/skill_dictionary.py    (canonical skills + synonyms)
   +-- backend/app/core/resume_processor.py    (PyMuPDF / python-docx + regex sections)
   +-- backend/app/core/job_analyzer.py        (cleaning + required/preferred extraction)
   +-- backend/app/core/skill_matcher.py       (evidence-based Found / Unverified / Missing)
   +-- backend/app/core/scoring_engine.py      (80% required + 20% preferred transparent formula)
   +-- backend/app/core/skill_gap_analyzer.py  (reasons, priority & next learning steps)
   +-- backend/app/core/career_recommender.py  (curated SQLite resource recommendations)
   +-- backend/app/core/chatbot_engine.py      (VELA finite state machine)
   |
   v
SQLAlchemy ORM --> SQLite Database (per-user isolated records)
```

## 2. AI Usage Policy Compliance
- No OpenAI, Gemini, Claude, LangChain, LangGraph, or generative AI services are used inside the application.
- No AI API key is needed to run or test the app.
- TF-IDF and cosine similarity are **excluded** (not approved). All matching uses text cleaning, tokenisation, regular expressions, a curated skill dictionary with synonyms, and weighted scoring.
- Rule-based features are never presented as AI/ML models.

## 3. Scoring Rules
- **Found** (`1.0`): Skill appears with supporting evidence in a project, experience, or certification.
- **Unverified** (`0.5`): Skill is listed/claimed without supporting evidence.
- **Missing** (`0.0`): Skill is not detected in the resume.
- **Formula:**
  - Both groups present: `Score = 0.80 × required_avg + 0.20 × preferred_avg`
  - Only one group present: that group counts for `100%`.
  - Both groups empty: show **no score**.
- Every score displays its calculation breakdown and is never described as a probability of being hired.

## 4. Security Architecture
- File validation: allowed extensions (`.pdf`, `.docx`), size cap, never executed.
- Authentication: salted password hashing, signed tokens stored via environment secret in `.env`.
- Authorization: every database query scoped to `current_user.id`.
- Privacy: explicit consent recorded before storing personal data; account & data deletion cascades cleanly.
