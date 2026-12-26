# Planned API Contract (FastAPI)

All endpoints live under `/api` and will be implemented starting in Phase 3.

| Method | Endpoint | Purpose | Phase |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Service health check (no auth) | 3 |
| `POST` | `/api/auth/register` | Register user with explicit data-storage consent | 4 |
| `POST` | `/api/auth/login` | Authenticate user and issue token | 4 |
| `GET` | `/api/auth/me` | Fetch current user profile | 4 |
| `PUT` | `/api/profile` | Update current user profile | 4 |
| `DELETE` | `/api/account` | Permanently delete user account and all personal data | 4 |
| `GET/POST/PUT` | `/api/resume` | Manage structured Resume Builder data | 5 |
| `POST` | `/api/resume/upload` | Upload PDF/DOCX, extract sections & skill evidence | 6 |
| `POST` | `/api/job/analyze` | Extract required and preferred skills from pasted JD | 7 |
| `POST` | `/api/analysis/match` | Match resume against JD and compute 80/20 score breakdown | 7–8 |
| `GET` | `/api/analysis/{id}/gaps` | Fetch Found / Unverified / Missing items with reasons | 8 |
| `GET` | `/api/roadmap/resources` | Query curated learning resources (with `url_verified`) | 9 |
| `POST/PUT` | `/api/roadmap/progress` | Track user completion status on curated resources | 9 |
| `POST` | `/api/vela/message` | Advance VELA rule-based state machine for current user | 10 |
| `GET` | `/api/dashboard/summary` | Aggregate completion, skills, latest score & progress | 11 |
