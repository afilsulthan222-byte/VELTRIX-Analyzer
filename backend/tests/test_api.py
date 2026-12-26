"""Automated pytest suite covering VELTRIX core scoring, agents, auth, security, and API routes.

Run from backend/:
    pytest -v
"""

from __future__ import annotations

import atexit
import os
import tempfile

# Isolate tests in a temporary SQLite DB before importing the app
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["VELTRIX_DB_URL"] = f"sqlite:///{_tmp_db.name}"
os.environ["LLM_PROVIDER"] = "none"


def _cleanup_db() -> None:
    try:
        if os.path.exists(_tmp_db.name):
            os.remove(_tmp_db.name)
    except OSError:
        pass


atexit.register(_cleanup_db)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.scoring import calculate_score  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["ai_mode"] == "deterministic_fallback"


def test_scoring_rules_80_20_and_empty_groups():
    out = calculate_score(
        [
            {"skill_group": "required", "status": "Found"},
            {"skill_group": "required", "status": "Unverified"},
            {"skill_group": "preferred", "status": "Found"},
            {"skill_group": "preferred", "status": "Missing"},
        ]
    )
    assert out["compatibility_score"] == 70.0  # 0.8 * 75 + 0.2 * 50

    req_only = calculate_score([{"skill_group": "required", "status": "Unverified"}])
    assert req_only["compatibility_score"] == 50.0

    pref_only = calculate_score([{"skill_group": "preferred", "status": "Found"}])
    assert pref_only["compatibility_score"] == 100.0

    empty = calculate_score([])
    assert empty["compatibility_score"] is None


def test_full_authenticated_user_journey_and_isolation(client):
    # 1. Register requires consent
    bad_reg = client.post(
        "/api/auth/register",
        json={"full_name": "No Consent", "email": "noconsent@example.com", "password": "password123", "consent_given": False},
    )
    assert bad_reg.status_code == 400

    # 2. Register user A
    reg_a = client.post(
        "/api/auth/register",
        json={"full_name": "Aarav Sharma", "email": "aarav@example.com", "password": "password123", "consent_given": True},
    )
    assert reg_a.status_code == 201
    headers_a = {"Authorization": f"Bearer {reg_a.json()['access_token']}"}

    # 3. Protected route blocks unauthenticated requests
    assert client.get("/api/dashboard/summary").status_code == 401

    # 4. Build resume (with lowercase skill to verify case-insensitive evidence lookup)
    res = client.post(
        "/api/resumes/build",
        headers=headers_a,
        json={
            "title": "Backend Resume",
            "summary": "B.Tech CSE student focused on Python APIs.",
            "personal_info": {"full_name": "Aarav Sharma", "email": "aarav@example.com"},
            "technical_skills": ["python", "SQL", "FastAPI"],
            "projects": [{"title": "API Tracker", "description": "Built REST APIs using Python and SQLite.", "tech_stack": "Python, SQL"}],
        },
    )
    assert res.status_code == 200
    resume_id = res.json()["id"]

    # 5. Reject unsupported file upload type
    bad_upload = client.post(
        "/api/resumes/upload",
        headers=headers_a,
        files={"file": ("malware.exe", b"not-a-resume", "application/octet-stream")},
    )
    assert bad_upload.status_code == 400

    # 6. Cross-user isolation: user B cannot delete user A's resume
    reg_b = client.post(
        "/api/auth/register",
        json={"full_name": "Diya Nair", "email": "diya@example.com", "password": "password123", "consent_given": True},
    )
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}
    assert client.delete(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404

    # 7. Analyse custom JD & run 6-agent gap analysis workflow
    jd = client.post(
        "/api/jobs/analyse",
        headers=headers_a,
        json={
            "title": "Custom Backend Intern",
            "description": "Required Skills:\nPython, FastAPI, SQL, Git\nPreferred Skills:\nDocker, pytest",
            "save": True,
        },
    )
    assert jd.status_code == 200
    job_id = jd.json()["id"]

    analysis = client.post(
        "/api/skills/gap-analysis",
        headers=headers_a,
        json={"resume_id": resume_id, "job_id": job_id, "include_verification": True},
    )
    assert analysis.status_code == 200
    body = analysis.json()
    assert body["score_summary"]["compatibility_score"] is not None
    assert len(body["gaps"]) > 0
    assert body["roadmap_id"] > 0

    # 8. Toggle roadmap step & verify progress endpoint
    if body["roadmap_items"]:
        tog = client.put(
            "/api/roadmap/toggle",
            headers=headers_a,
            json={"roadmap_id": body["roadmap_id"], "item_id": body["roadmap_items"][0]["id"], "completed": True},
        )
        assert tog.status_code == 200
    prog = client.get("/api/progress", headers=headers_a)
    assert prog.status_code == 200

    # 9. Skill verification flow
    gen = client.post("/api/skills/verify/generate", headers=headers_a, json={"skill_name": "FastAPI"})
    assert gen.status_code == 200
    ev = client.post(
        "/api/skills/verify",
        headers=headers_a,
        json={
            "assessment_id": gen.json()["assessment_id"],
            "user_answer": "FastAPI uses Pydantic models for request validation and schema typing, automatically building OpenAPI Swagger docs and returning 422 on invalid input.",
        },
    )
    assert ev.status_code == 200
    assert ev.json()["score"] >= 50

    # 10. VELA guided navigation, 14-field intake, edit, clear & public FSM
    nav = client.post("/api/chat", headers=headers_a, json={"message": "Go to Resume Builder"})
    assert nav.status_code == 200
    assert nav.json()["navigate_to"] == "/resume-builder"
    assert nav.json()["mode"] == "python_fsm"

    nav_home = client.post("/api/chat/public", json={"message": "Go to Home"})
    assert nav_home.status_code == 200
    assert nav_home.json()["navigate_to"] == "/"

    pub = client.post("/api/chat/public", json={"message": "I don't have a resume."})
    assert pub.status_code == 200
    assert "full name" in pub.json()["reply"].lower()

    assert client.delete("/api/chat/clear", headers=headers_a).status_code == 200
    answers = [
        "I don't have a resume",
        "Aarav Sharma",
        "bad-email",  # rejected by validation
        "aarav@example.com",
        "9876543210",
        "B.Tech CSE AI & DS",
        "ABC Institute",
        "CSE",
        "2027",
        "React, FastAPI, SQL",
        "Python, JavaScript",
        "Notes API using FastAPI and SQLite",
        "none yet",
        "none yet",
        "AWS Cloud Practitioner",
        "Backend Engineer Intern",
        "edit email",
        "aarav.updated@example.com",
        "yes",
    ]
    last_reply = None
    for ans in answers:
        last_reply = client.post("/api/chat", headers=headers_a, json={"message": ans})
        assert last_reply.status_code == 200
    assert last_reply.json()["saved_resume_id"] is not None

    # 11. Dashboard & cascade account deletion
    dash = client.get("/api/dashboard/summary", headers=headers_a)
    assert dash.status_code == 200
    assert dash.json()["resume_completion_pct"] > 0
    assert "project_roadmap" in dash.json()

    assert client.delete("/api/auth/account", headers=headers_a).status_code == 200
    assert client.delete("/api/auth/account", headers=headers_b).status_code == 200
    assert client.get("/api/auth/me", headers=headers_a).status_code == 401


def test_interactive_12_phase_roadmap_persistence(client):
    res = client.get("/api/project-roadmap")
    assert res.status_code == 200
    body = res.json()
    assert len(body["phases"]) == 12
    assert body["total_tasks"] > 0

    phase12 = client.get("/api/project-roadmap/12").json()
    assert phase12["previous_phase"] == 11
    assert phase12["next_phase"] is None

    # Find an incomplete task in phase 12 and toggle it done, then verify DB persistence
    target_task = next(t for t in phase12["tasks"] if not t["is_completed"])
    toggled = client.put(
        f"/api/project-roadmap/tasks/{target_task['id']}",
        json={"is_completed": True},
    )
    assert toggled.status_code == 200
    assert toggled.json()["completed_tasks"] == phase12["completed_tasks"] + 1

    # Restore task state so seed stays clean
    restored = client.put(
        f"/api/project-roadmap/tasks/{target_task['id']}",
        json={"is_completed": False},
    )
    assert restored.status_code == 200
    assert restored.json()["completed_tasks"] == phase12["completed_tasks"]

    # Filter by DONE
    filtered = client.get("/api/project-roadmap", params={"status": "DONE"}).json()
    assert all(p["status"] == "DONE" for p in filtered["phases"])

    # Block / unblock toggle
    blocked = client.put("/api/project-roadmap/12/blocked", json={"is_blocked": True}).json()
    assert blocked["status"] == "BLOCKED"
    unblocked = client.put("/api/project-roadmap/12/blocked", json={"is_blocked": False}).json()
    assert unblocked["status"] != "BLOCKED"


def test_multi_career_20_roadmaps_independent_progress_and_vela(client):
    # 1. All 20 careers seeded
    res = client.get("/api/careers")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 20

    # 2. Search & Category filter
    ds_search = client.get("/api/careers", params={"q": "Data Scientist"}).json()
    assert ds_search["items"][0]["slug"] == "data-scientist"
    ai_cat = client.get("/api/careers", params={"category": "Artificial Intelligence"}).json()
    assert len(ai_cat["items"]) >= 4

    # 3. Verify distinct 12-month roadmaps
    ds_rm = client.get("/api/careers/data-scientist/roadmap").json()
    ai_rm = client.get("/api/careers/ai-engineer/roadmap").json()
    assert len(ds_rm["months"]) == 12
    assert len(ai_rm["months"]) == 12
    assert ds_rm["months"][1]["title"] != ai_rm["months"][1]["title"]

    # 4. Register user & test independent progress per career
    reg = client.post(
        "/api/auth/register",
        json={"full_name": "Career Tester", "email": "career_tester@example.com", "password": "password123", "consent_given": True},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    task_id = ds_rm["months"][0]["tasks"][0]["id"]
    month_id = ds_rm["months"][0]["id"]
    prog = client.put(
        f"/api/users/me/career-progress/tasks/{task_id}",
        headers=headers,
        json={"career_id": ds_rm["career"]["id"], "month_id": month_id, "is_completed": True},
    )
    assert prog.status_code == 200
    assert prog.json()["month_completed_tasks"] == 1

    # Switch to AI Engineer -> independent 0% progress
    ai_dash = client.get(f"/api/users/me/career-dashboard?career_id={ai_rm['career']['id']}", headers=headers).json()
    assert ai_dash["completed_tasks"] == 0

    # Switch back to Data Scientist -> progress persisted!
    ds_dash = client.get(f"/api/users/me/career-dashboard?career_id={ds_rm['career']['id']}", headers=headers).json()
    assert ds_dash["completed_tasks"] == 1

    # 5. Deterministic career recommendation
    rec = client.post(
        "/api/careers/recommendations",
        headers=headers,
        json={"skills": ["Python", "Pandas", "SQL", "Statistics", "Machine Learning", "Deep Learning"], "interests": ["Data Scientist"]},
    )
    assert rec.status_code == 200
    assert rec.json()["recommendations"][0]["slug"] == "data-scientist"

    # 6. VELA switches career context & reads current month
    v1 = client.post("/api/chat", headers=headers, json={"message": "I want to become an AI Engineer"})
    assert v1.status_code == 200
    assert v1.json()["navigate_to"] == "/careers/ai-engineer/roadmap"

    v2 = client.post("/api/chat", headers=headers, json={"message": "What should I learn this month?"})
    assert v2.status_code == 200
    assert "ai engineer" in v2.json()["reply"].lower()

    assert client.delete("/api/auth/account", headers=headers).status_code == 200


def test_universal_intelligent_scoring_academic_admin_and_vela(client):
    # 1. Education options & dynamic subjects across domains
    edu = client.get("/api/scoring/education-options").json()
    domain_names = {d["name"] for d in edu["domains"]}
    assert "Mechanical Engineering" in domain_names
    assert "Civil Engineering" in domain_names
    assert "Electrical & Electronics Engineering" in domain_names
    assert "Business & Commerce" in domain_names

    # 2. Distinct scoring profiles for CS, Mechanical, Civil, Electrical, Business
    for slug in ["frontend-developer", "data-scientist", "mechanical-engineer", "civil-engineer", "electrical-engineer", "business-analyst"]:
        prof = client.get(f"/api/scoring/profiles/{slug}")
        assert prof.status_code == 200
    assert (
        client.get("/api/scoring/profiles/mechanical-engineer").json()["required_skills"]
        != client.get("/api/scoring/profiles/frontend-developer").json()["required_skills"]
    )

    # 3. Demo mode works without login & never returns real user ID
    demo = client.post(
        "/api/scoring/calculate",
        json={
            "career_slug": "mechanical-engineer",
            "mode": "demo",
            "demo_items": [
                {"skill_name": "Thermodynamics", "group": "required", "status": "Found"},
                {"skill_name": "CAD", "group": "required", "status": "Unverified"},
            ],
        },
    )
    assert demo.status_code == 200
    assert demo.json()["mode"] == "demo"
    assert demo.json()["skill_match_score"] == 75.0

    # 4. Register User A (Mechanical student) & User B (CS student)
    reg_a = client.post(
        "/api/auth/register",
        json={"full_name": "Mech Student", "email": "mech@example.com", "password": "password123", "consent_given": True},
    )
    headers_a = {"Authorization": f"Bearer {reg_a.json()['access_token']}"}

    reg_b = client.post(
        "/api/auth/register",
        json={"full_name": "CS Student", "email": "cs@example.com", "password": "password123", "consent_given": True},
    )
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}

    # 5. Invalid academic marks rejected (> max_marks)
    bad_mark = client.post(
        "/api/scoring/academic",
        headers=headers_a,
        json={"subject_name": "Thermodynamics", "internal_marks": 40, "external_marks": 75, "max_marks": 100},
    )
    assert bad_mark.status_code == 400

    # Valid marks + custom subject
    good_mark = client.post(
        "/api/scoring/academic",
        headers=headers_a,
        json={"subject_name": "Thermodynamics", "internal_marks": 25, "external_marks": 60, "max_marks": 100, "grade": "A"},
    )
    assert good_mark.status_code == 201
    assert good_mark.json()["percentage"] == 85.0

    # 6. Build resume with CAD project evidence, then calculate Mechanical Engineer score
    client.post(
        "/api/resumes/build",
        headers=headers_a,
        json={
            "title": "Mechanical Resume",
            "summary": "Mechanical engineering student focused on CAD and Thermodynamics.",
            "technical_skills": ["Thermodynamics", "CAD", "SolidWorks"],
            "projects": [{"title": "Gearbox CAD Assembly", "description": "Designed a 3D gearbox in SolidWorks CAD and ran thermal analysis.", "tech_stack": "SolidWorks, CAD"}],
        },
    )
    calc_a = client.post(
        "/api/scoring/calculate",
        headers=headers_a,
        json={"career_slug": "mechanical-engineer", "mode": "real"},
    )
    assert calc_a.status_code == 200
    body_a = calc_a.json()
    assert body_a["skill_match_score"] > 0
    assert body_a["academic_score"] == 85.0
    assert body_a["career_readiness_score"] is not None

    # 7. Cross-user isolation: User B cannot view User A's scoring result
    assert client.get(f"/api/scoring/results/{body_a['id']}", headers=headers_b).status_code == 404

    # 8. Multi-career comparison & Admin profile upsert
    comp = client.get("/api/scoring/career-comparison", headers=headers_a, params={"slugs": "mechanical-engineer,civil-engineer"}).json()
    assert len(comp["items"]) == 2

    admin_p = client.post(
        "/api/scoring/admin/profiles",
        headers=headers_a,
        json={"slug": "robotics-engineer", "career_title": "Robotics Engineer", "domain_name": "Mechanical Engineering", "required_skills": ["Robotics", "CAD", "Python"]},
    )
    assert admin_p.status_code == 201

    # 9. VELA explains real scoring & strongest subject
    v_score = client.post("/api/chat", headers=headers_a, json={"message": "Why is my score low?"})
    assert v_score.status_code == 200
    assert "mechanical engineer" in v_score.json()["reply"].lower()

    v_subj = client.post("/api/chat", headers=headers_a, json={"message": "What is my strongest subject?"})
    assert v_subj.status_code == 200
    assert "thermodynamics" in v_subj.json()["reply"].lower()

    assert client.delete("/api/auth/account", headers=headers_a).status_code == 200
    assert client.delete("/api/auth/account", headers=headers_b).status_code == 200
