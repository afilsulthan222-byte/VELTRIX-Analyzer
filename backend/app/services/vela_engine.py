"""VELA — Transparent Python Finite-State Machine (FSM) Career Companion.

Capabilities (works 100% offline with ZERO paid AI API keys):
  A. Guided Navigation — detects navigation intents and returns `navigate_to` route
  B. 14-Field Resume Intake — step-by-step collection with validation & edit support
  C. Skill Coaching — analyzes user's actual DB skills, missing/unverified gaps & tasks
  D. Career Guidance — answers questions about resumes, interviews, roles, and readiness
  E. Explicit Consent — confirms before saving collected personal details to SQLite

Modular design allows an optional external LLM to be plugged in later without
changing the API contract.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

# Ordered 14-field resume intake workflow
INTAKE_STEPS: List[Tuple[str, str, str]] = [
    ("full_name", "Full Name", "Let's build your professional resume step by step! First, what is your **full name**?"),
    ("email", "Email", "Great! What **email address** should appear on your resume?"),
    ("phone", "Phone Number", "What is your **phone number**? (Or type 'skip' if you prefer not to share it.)"),
    ("qualification", "Qualification", "What **educational qualification / degree** are you pursuing or have completed (e.g., B.Tech CSE AI & DS)?"),
    ("college", "College / University", "Which **college or university** do you attend (or graduated from)?"),
    ("department", "Department", "Which **department or specialization** (e.g., Computer Science, AI & DS)?"),
    ("graduation_year", "Graduation Year", "What is your expected or completed **graduation year** (e.g., 2027)?"),
    ("technical_skills", "Technical Skills", "Which **technical skills** have you learned (e.g., React, FastAPI, SQL, Docker, Git)? Separate them with commas."),
    ("programming_languages", "Programming Languages", "Which **programming languages** do you know (e.g., Python, JavaScript, Java, C++)?"),
    ("projects", "Projects", "Briefly describe your best **project** (title + what you built + tools used), or type 'none yet'."),
    ("internships", "Internships", "Do you have any **internships**? Share role, company, and what you did (or type 'none yet')."),
    ("experience", "Work Experience", "Any other **work, research, or club experience**? (Or type 'none yet'.)"),
    ("certifications", "Certifications", "List any relevant **certifications or completed courses** (or type 'none yet')."),
    ("career_interests", "Career Interests", "Finally, what **target job role or career interest** are you aiming for (e.g., Backend Intern, React Developer, Data Analyst)?"),
]

FIELD_ORDER = [step[0] for step in INTAKE_STEPS]
FIELD_LABELS = {step[0]: step[1] for step in INTAKE_STEPS}
FIELD_PROMPTS = {step[0]: step[2] for step in INTAKE_STEPS}

NAVIGATION_INTENTS: List[Tuple[List[str], str, str]] = [
    (["resume builder", "build resume", "create resume", "make resume", "edit resume", "open builder"], "/resume-builder", "Resume Builder"),
    (["upload resume", "resume upload", "analyse resume", "analyze resume", "resume analyser", "resume analyzer", "parse resume", "scan resume"], "/resume-analyser", "Resume Analyser"),
    (["job discovery", "job analysis", "job match", "job matching", "find job", "jobs", "target role", "paste jd"], "/jobs", "Job Discovery"),
    (["skill gap", "gap analysis", "missing skills", "compare skills", "open gap"], "/skill-gap", "Skill Gap Analyser"),
    (["learning recommendation", "learning roadmap", "recommendations", "courses", "study plan", "what to learn"], "/roadmap", "Learning Roadmap"),
    (["explore careers", "all careers", "career list", "browse careers"], "/careers", "Explore Careers"),
    (["compare careers", "career comparison"], "/careers/compare", "Compare Careers"),
    (["career dashboard", "my career progress"], "/career-dashboard", "Career Dashboard"),
    (["universal scoring", "scoring page", "open scoring"], "/scoring", "Universal Scoring Engine"),
    (["project roadmap", "12 phase", "12-phase", "build roadmap", "phases", "roadmap page"], "/build-roadmap", "12-Phase Project Roadmap"),
    (["dashboard", "home overview", "my overview", "open dashboard"], "/dashboard", "Dashboard"),
    (["career progress", "progress tracker", "my progress", "timeline"], "/progress", "Career Progress"),
    (["profile", "privacy", "delete account", "my account", "settings"], "/profile", "Profile & Privacy"),
    (["landing", "home page", "go home", "go to home", "home"], "/", "Home"),
]

EDIT_FIELD_ALIASES = {
    "name": "full_name",
    "full name": "full_name",
    "email": "email",
    "phone": "phone",
    "mobile": "phone",
    "number": "phone",
    "qualification": "qualification",
    "degree": "qualification",
    "education": "qualification",
    "college": "college",
    "university": "college",
    "department": "department",
    "branch": "department",
    "year": "graduation_year",
    "graduation": "graduation_year",
    "graduation year": "graduation_year",
    "technical skills": "technical_skills",
    "tech skills": "technical_skills",
    "skills": "technical_skills",
    "languages": "programming_languages",
    "programming": "programming_languages",
    "programming languages": "programming_languages",
    "project": "projects",
    "projects": "projects",
    "internship": "internships",
    "internships": "internships",
    "experience": "experience",
    "work": "experience",
    "certification": "certifications",
    "certifications": "certifications",
    "certificate": "certifications",
    "career": "career_interests",
    "role": "career_interests",
    "target role": "career_interests",
    "career interests": "career_interests",
}

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
YEAR_RE = re.compile(r"^(19|20)\d{2}$")


def _split_list(text: str) -> List[str]:
    if text.strip().lower() in {"none", "none yet", "no", "skip", "n/a", "-"}:
        return []
    parts = re.split(r"[,;\n]+|\band\b", text)
    cleaned: List[str] = []
    seen = set()
    for p in parts:
        item = p.strip(" .")
        if 1 <= len(item) <= 50 and item.lower() not in seen:
            seen.add(item.lower())
            cleaned.append(item)
    return cleaned


def _format_summary(data: Dict[str, Any]) -> str:
    def fmt(key: str) -> str:
        val = data.get(key)
        if isinstance(val, list):
            return ", ".join(val) if val else "None added yet"
        return str(val).strip() if val else "Not provided"

    lines = [
        "Here is the resume draft I collected (zero qualifications were invented):",
        f"• Name: {fmt('full_name')}",
        f"• Email: {fmt('email')}",
        f"• Phone: {fmt('phone')}",
        f"• Qualification: {fmt('qualification')}",
        f"• College: {fmt('college')}",
        f"• Department: {fmt('department')}",
        f"• Graduation Year: {fmt('graduation_year')}",
        f"• Technical Skills: {fmt('technical_skills')}",
        f"• Programming Languages: {fmt('programming_languages')}",
        f"• Projects: {fmt('projects')}",
        f"• Internships: {fmt('internships')}",
        f"• Experience: {fmt('experience')}",
        f"• Certifications: {fmt('certifications')}",
        f"• Career Interests: {fmt('career_interests')}",
        "",
        "Reply **'yes'** to save this draft to your database (Resume Builder & Profile), "
        "**'edit <field>'** (e.g. 'edit skills' or 'edit email') to fix anything, or **'no'** to cancel.",
    ]
    return "\n".join(lines)


def _validate_field(field: str, value: str) -> Tuple[bool, Any, Optional[str]]:
    raw = value.strip()
    lower = raw.lower()
    if lower in {"skip", "none", "none yet", "no", "n/a"}:
        if field in {"full_name", "email"}:
            return False, None, f"{FIELD_LABELS[field]} is helpful for a resume header. Please enter a valid {FIELD_LABELS[field].lower()} (or type 'cancel')."
        return True, [] if field in {"technical_skills", "programming_languages"} else "", None

    if field == "email":
        if not EMAIL_RE.match(raw):
            return False, None, "That doesn't look like a valid email address. Please enter something like `name@college.edu`."
        return True, raw.lower(), None

    if field == "phone":
        digits = re.sub(r"\D", "", raw)
        if len(digits) < 7 or len(digits) > 15:
            return False, None, "Please enter a valid phone number (7–15 digits) or type 'skip'."
        return True, raw, None

    if field == "graduation_year":
        if not YEAR_RE.match(raw):
            return False, None, "Please enter a 4-digit graduation year (for example, `2027`)."
        return True, raw, None

    if field in {"technical_skills", "programming_languages"}:
        items = _split_list(raw)
        if not items:
            return False, None, f"Please enter at least one item separated by commas, or type 'none yet'."
        return True, items, None

    return True, raw, None


def _detect_navigation(lower: str) -> Optional[Tuple[str, str]]:
    nav_verb = any(w in lower for w in ["go to", "open", "take me", "navigate", "show me", "visit", "where is"])
    for phrases, route, label in NAVIGATION_INTENTS:
        for phrase in phrases:
            if phrase in lower:
                # Avoid hijacking single generic words unless a navigation verb is present
                if nav_verb or len(phrase.split()) >= 2 or phrase in {"dashboard", "roadmap", "jobs"}:
                    return route, label
    return None


def _answer_guidance(lower: str, user_context: Dict[str, Any]) -> Optional[Tuple[str, Optional[str]]]:
    if any(k in lower for k in ["my skills", "analyze my skills", "analyse my skills", "skill coach", "coach"]):
        skills = user_context.get("skills") or []
        missing = user_context.get("missing_gaps") or []
        unverified = user_context.get("unverified_gaps") or []
        if not skills and not missing and not unverified:
            return (
                "I don't see any saved skills yet. Say **'build resume'** to start my guided 14-step intake, "
                "or open **Resume Analyser** to upload a PDF/DOCX resume.",
                None,
            )
        parts = []
        if skills:
            parts.append(f"**Your recorded skills ({len(skills)}):** {', '.join(skills[:10])}.")
        if missing:
            parts.append(f"**Missing (priority gaps):** {', '.join(missing[:5])}.")
        if unverified:
            parts.append(f"**Unverified (need project evidence):** {', '.join(unverified[:5])}.")
        parts.append("Focus on turning 1–2 Unverified skills into **Found** by adding concrete project bullets, then follow your Learning Roadmap for Missing skills.")
        return "\n".join(parts), None

    if any(k in lower for k in ["skill gap", "what am i missing", "gaps"]):
        missing = user_context.get("missing_gaps") or []
        unverified = user_context.get("unverified_gaps") or []
        if missing or unverified:
            return (
                f"From your latest analysis:\n"
                f"• Missing: {', '.join(missing[:5]) or 'none'}\n"
                f"• Unverified: {', '.join(unverified[:5]) or 'none'}\n"
                "Open **Skill Gap Analyser** to view exact evidence snippets and run quick verification checks.",
                "/skill-gap",
            )
        return (
            "You haven't run a Skill Gap Analysis yet. Paste a job description or pick a sample role template in **Skill Gap Analyser** to compare against your resume.",
            "/skill-gap",
        )

    if any(k in lower for k in ["interview", "prepare for interview", "viva"]):
        return (
            "Practical interview prep checklist:\n"
            "1. Be ready to explain **one project end-to-end** (problem, stack, schema, one bug you fixed).\n"
            "2. Review core **SQL joins**, **REST HTTP status codes**, **Git branching**, and basic **DSA** complexity.\n"
            "3. Practice answering the rubric checks inside **Skill Gap Analyser → Verify Skill**.",
            None,
        )

    if any(k in lower for k in ["resume tip", "resume preparation", "improve resume", "better resume"]):
        return (
            "Strong student resumes prove skills instead of just listing them:\n"
            "• Keep contact details, education, skills, 2–3 solid projects, and internships/certs clean.\n"
            "• Describe each project using **Action + Tool + Result** (e.g., 'Built FastAPI REST endpoints with SQLite and pytest').\n"
            "• Use **Resume Analyser** to inspect which skills actually have supporting evidence snippets.",
            "/resume-builder",
        )

    if any(k in lower for k in ["readiness", "score", "how is score", "80/20"]):
        return (
            "VELTRIX uses a transparent coverage formula — never a hiring probability:\n"
            "• **Found** (project/internship/cert evidence) = `1.0`\n"
            "• **Unverified** (listed without evidence) = `0.5`\n"
            "• **Missing** (not detected) = `0.0`\n"
            "• **Score** = `80% × required avg + 20% × preferred avg` (100% if one group is empty).",
            None,
        )

    if any(k in lower for k in ["career opportunit", "job role", "which role", "career path"]):
        return (
            "Common entry-level roles you can compare inside **Job Discovery**:\n"
            "• **Junior Python / FastAPI Backend Intern** — Python, SQL, REST APIs, Git\n"
            "• **Frontend React Developer Intern** — React, JavaScript, HTML/CSS, Tailwind CSS\n"
            "• **AI / Data Science Intern** — Python, Pandas, SQL, ML fundamentals\n"
            "• **Full-Stack Software Engineer Trainee** — React + Python/Node + SQL",
            "/jobs",
        )

    if any(k in lower for k in ["how to use", "help", "what can you do", "features", "guide me"]):
        return (
            "Here is what I can do using my transparent Python finite-state machine:\n"
            "1. **Guided Navigation** — say *'go to Resume Builder'*, *'open Skill Gap'*, or *'open Roadmap'*.\n"
            "2. **14-Step Resume Intake** — say *'I don't have a resume'* or *'start intake'*.\n"
            "3. **Skill Coaching** — say *'analyse my skills'* or *'what am I missing'*.\n"
            "4. **Career Q&A** — ask about *resume tips*, *interview prep*, *job roles*, or *how scoring works*.",
            None,
        )

    return None


def process_vela_message(
    current_state: str,
    collected_data: Dict[str, Any],
    user_message: str,
    user_context: Dict[str, Any],
) -> Tuple[str, str, Dict[str, Any], bool, str, Optional[str], Optional[str]]:
    """Advance VELA's Python finite-state machine.

    Returns:
      (reply_text, next_state, updated_data, ready_to_save, mode, navigate_to, highlight_label)
    """
    msg = user_message.strip()
    lower = msg.lower()
    data = dict(collected_data or {})
    mode = "python_fsm"

    # Global commands (always responsive)
    if lower in {"cancel", "stop intake", "exit intake"}:
        return (
            "Intake paused — I didn't save anything. Ask me about navigation, your skill gaps, or say **'build resume'** to begin again.",
            "welcome",
            data,
            False,
            mode,
            None,
            None,
        )

    if any(k in lower for k in ["reset", "start over", "new resume", "start intake"]):
        return (
            FIELD_PROMPTS["full_name"],
            "intake:full_name",
            {},
            False,
            mode,
            None,
            None,
        )

    # Check edit commands (e.g., "edit email", "change skills")
    edit_match = re.match(r"^(?:edit|change|update|fix)\s+(.+)$", lower)
    if edit_match and (current_state == "confirm_save" or current_state.startswith("intake:") or data):
        target_phrase = edit_match.group(1).strip()
        field_key = EDIT_FIELD_ALIASES.get(target_phrase)
        if field_key:
            return (
                f"Sure — let's update **{FIELD_LABELS[field_key]}**. {FIELD_PROMPTS[field_key]}",
                f"edit:{field_key}",
                data,
                False,
                mode,
                None,
                None,
            )

    # Handle explicit navigation request ONLY when not mid-answer inside an intake field
    # (or always when the user says an explicit navigation phrase like "go to ...", "open ...")
    explicit_nav = any(w in lower for w in ["go to ", "open ", "take me to ", "navigate to ", "show me "])
    if explicit_nav or not (current_state.startswith("intake:") or current_state.startswith("edit:")):
        nav = _detect_navigation(lower)
        if nav:
            route, label = nav
            return (
                f"Taking you to **{label}** now!",
                current_state,
                data,
                False,
                mode,
                route,
                label,
            )

    # Handle single-field edit mode and return straight back to summary confirmation
    if current_state.startswith("edit:"):
        field = current_state.split(":", 1)[1]
        ok, parsed_val, err = _validate_field(field, msg)
        if not ok:
            return err or "Invalid input.", current_state, data, False, mode, None, None
        data[field] = parsed_val
        return (
            f"Updated **{FIELD_LABELS[field]}**!\n\n{_format_summary(data)}",
            "confirm_save",
            data,
            False,
            mode,
            None,
            None,
        )

    # Active 14-field step-by-step intake workflow
    if current_state.startswith("intake:"):
        field = current_state.split(":", 1)[1]
        if field in FIELD_ORDER:
            ok, parsed_val, err = _validate_field(field, msg)
            if not ok:
                return err or "Invalid input.", current_state, data, False, mode, None, None
            data[field] = parsed_val
            idx = FIELD_ORDER.index(field)
            if idx + 1 < len(FIELD_ORDER):
                next_field = FIELD_ORDER[idx + 1]
                progress = f"({idx + 2}/{len(FIELD_ORDER)}) "
                return (
                    f"{progress}{FIELD_PROMPTS[next_field]}",
                    f"intake:{next_field}",
                    data,
                    False,
                    mode,
                    None,
                    None,
                )
            return _format_summary(data), "confirm_save", data, False, mode, None, None

    # Confirm save before persisting personal details
    if current_state == "confirm_save":
        if lower in {"yes", "y", "save", "confirm", "sure", "ok", "go ahead", "please save"}:
            return (
                "Saved your resume draft and updated your profile! Let me open **Resume Builder** so you can review, tweak, and download as PDF.",
                "completed",
                data,
                True,
                mode,
                "/resume-builder",
                "Resume Builder",
            )
        if lower in {"no", "n", "don't save", "dont save", "cancel"}:
            return (
                "Got it — I haven't saved any personal information. Say **'edit <field>'** to adjust anything, or **'reset'** to start over.",
                "welcome",
                data,
                False,
                mode,
                None,
                None,
            )
        return (
            "Please reply **'yes'** to save this resume draft, **'edit <field>'** (for example, 'edit skills') to change a detail, or **'no'** to cancel.",
            "confirm_save",
            data,
            False,
            mode,
            None,
            None,
        )

    # Scoring & Academic Subject Q&A backed by real DB results
    if any(k in lower for k in ["why is my", "score low", "explain my score", "scoring result"]):
        sr = user_context.get("latest_scoring")
        if sr:
            missing_list = [b["skill_name"] for b in sr.get("skill_breakdown", []) if b["status"] == "Missing"]
            unv_list = [b["skill_name"] for b in sr.get("skill_breakdown", []) if b["status"] == "Unverified"]
            return (
                f"Here is your actual **{sr['career_title']}** scoring breakdown:\n"
                f"• **Skill Match Score:** {sr['skill_match_score']}% (`{sr['formula_note']}`)\n"
                f"• **Career Readiness:** {sr['career_readiness_score']}%\n"
                f"• **Missing skills:** {', '.join(missing_list[:5]) or 'none'}\n"
                f"• **Unverified skills:** {', '.join(unv_list[:5]) or 'none'}",
                current_state,
                data,
                False,
                mode,
                "/scoring",
                "Universal Scoring",
            )
        return (
            "You haven't run a Universal Score yet. Open **Universal Scoring** to select your career and calculate your real score.",
            current_state,
            data,
            False,
            mode,
            "/scoring",
            "Universal Scoring",
        )

    if any(k in lower for k in ["improve my score", "how can i improve"]):
        sr = user_context.get("latest_scoring")
        if sr and sr.get("recommendations"):
            lines = [f"• **{r['skill_name']}** ({r['status']}): {r['action']}" for r in sr["recommendations"][:4]]
            return (
                f"Top ways to raise your **{sr['career_title']}** score:\n" + "\n".join(lines),
                current_state,
                data,
                False,
                mode,
                "/scoring",
                "Universal Scoring",
            )

    if any(k in lower for k in ["strongest subject", "weakest subject", "my subjects", "academic score"]):
        acad = user_context.get("academic_summary")
        if acad and acad.get("strongest"):
            return (
                f"Based on your entered academic marks:\n"
                f"• **Strongest subject:** {acad['strongest']['subject_name']} ({acad['strongest']['percentage']}%)\n"
                f"• **Overall Academic Percentage:** {acad['overall']}%\n"
                f"• **Needs focus:** {acad['weakest']['subject_name']} ({acad['weakest']['percentage']}%)",
                current_state,
                data,
                False,
                mode,
                "/scoring",
                "Academic Assessment",
            )
        return (
            "You haven't entered any academic subject marks yet. Open **Universal Scoring → Academic Subjects** to record your marks.",
            current_state,
            data,
            False,
            mode,
            "/scoring",
            "Academic Assessment",
        )

    # Multi-Career Context Intents (handled with live DB career context)
    career_catalog = user_context.get("career_catalog") or []
    for c in career_catalog:
        c_title_lower = c["title"].lower()
        if any(
            phrase in lower
            for phrase in [
                f"become a {c_title_lower}",
                f"become an {c_title_lower}",
                f"switch to {c_title_lower}",
                f"want {c_title_lower}",
                f"choose {c_title_lower}",
                f"select {c_title_lower}",
            ]
        ):
            data["selected_career_id"] = c["id"]
            data["selected_career_slug"] = c["slug"]
            data["selected_career_title"] = c["title"]
            skills_preview = ", ".join((c.get("required_skills") or [])[:6])
            reply = (
                f"Switched your primary career context to **{c['title']}** ({c['category']} • {c['difficulty']})!\n\n"
                f"• **Overview:** {c['description']}\n"
                f"• **Core Skills:** {skills_preview}\n\n"
                f"Opening your **12-Month {c['title']} Roadmap** — start with Month 1 and check off tasks as you go!"
            )
            return reply, "career_active", data, False, mode, f"/careers/{c['slug']}/roadmap", f"{c['title']} Roadmap"

    if any(k in lower for k in ["what should i learn this month", "current month", "this month", "next task"]):
        active_career = user_context.get("active_career")
        if active_career:
            pending = active_career.get("pending_tasks") or []
            pending_text = "\n".join(f"• {t}" for t in pending[:4]) if pending else "• All tasks for this month are done!"
            return (
                f"You are currently on **Month {active_career['current_month']}: {active_career['month_title']}** "
                f"in **{active_career['title']}** ({active_career['progress_pct']}% overall).\n\n"
                f"**Pending tasks this month:**\n{pending_text}",
                current_state,
                data,
                False,
                mode,
                f"/careers/{active_career['slug']}/months/{active_career['current_month']}",
                f"Month {active_career['current_month']}",
            )
        return (
            "You haven't selected a career yet! Say **\"I want to become a Data Scientist\"** (or any of our 20 careers), "
            "or open **Explore Careers** to pick your path.",
            current_state,
            data,
            False,
            mode,
            "/careers",
            "Explore Careers",
        )

    if any(k in lower for k in ["which career is suitable", "which career suits", "recommend a career", "career recommendation", "best career for me"]):
        recs = user_context.get("career_recommendations") or []
        if recs:
            top_lines = "\n".join(
                f"• **{r['title']}** ({r['match_percentage']}% match) — {r['explanation']}"
                for r in recs[:3]
            )
            return (
                f"Based on your recorded skills and interests, here are your top matches:\n{top_lines}\n\n"
                "Say **\"I want to become a <Career>\"** to switch your roadmap, or tell me your interests, skills, and degree to refine these.",
                current_state,
                data,
                False,
                mode,
                "/careers",
                "Explore Careers",
            )
        return (
            "Let's find the best career path for you! Tell me your **interests, existing skills, education, and programming experience**, "
            "or open **Explore Careers** to run the Personalized Career Recommendation Engine.",
            current_state,
            data,
            False,
            mode,
            "/careers",
            "Explore Careers",
        )

    completed_match = re.search(r"(?:i\s+)?(?:completed|finished|done\s+with)\s+(.+)", lower)
    if completed_match:
        phrase = completed_match.group(1).strip(" .!")
        active_career = user_context.get("active_career")
        if active_career and active_career.get("pending_task_objs"):
            matches = [
                t for t in active_career["pending_task_objs"]
                if any(word in t["task_name"].lower() for word in phrase.split() if len(word) > 2)
            ]
            if matches:
                target = matches[0]
                data["pending_complete_task_id"] = target["id"]
                data["pending_complete_task_name"] = target["task_name"]
                return (
                    f"I found a matching task in **{active_career['title']} (Month {active_career['current_month']})**:\n"
                    f"• **{target['task_name']}**\n\n"
                    "Should I mark this task as completed in your database? (Reply **'confirm task'** or **'no'**)",
                    "confirm_task_complete",
                    data,
                    False,
                    mode,
                    None,
                    None,
                )

    if current_state == "confirm_task_complete":
        if lower in {"confirm task", "yes", "y", "confirm", "ok"} and data.get("pending_complete_task_id"):
            task_name = data.get("pending_complete_task_name", "task")
            data["confirmed_task_id"] = data.pop("pending_complete_task_id")
            data.pop("pending_complete_task_name", None)
            return (
                f"Marked **{task_name}** as completed and updated your career progress!",
                "career_active",
                data,
                False,
                mode,
                None,
                None,
            )
        data.pop("pending_complete_task_id", None)
        data.pop("pending_complete_task_name", None)
        return "Okay, I left that task unchanged.", "career_active", data, False, mode, None, None

    # Check skill coaching / career Q&A intents
    guidance = _answer_guidance(lower, user_context)
    if guidance:
        reply_text, route = guidance
        return reply_text, current_state, data, False, mode, route, None

    # Trigger resume intake from welcome/completed
    if any(k in lower for k in ["no resume", "don't have a resume", "dont have a resume", "first resume", "build my resume", "create my resume"]):
        return (
            f"No problem! I'll collect your details one question at a time without inventing anything.\n(1/{len(FIELD_ORDER)}) {FIELD_PROMPTS['full_name']}",
            "intake:full_name",
            {},
            False,
            mode,
            None,
            None,
        )

    # Honest fallback response
    return (
        "I'm VELA, running as a transparent **Python finite-state machine** (no external paid AI API needed). "
        "Try saying:\n"
        "• **\"I don't have a resume\"** (guided 14-step builder)\n"
        "• **\"Analyse my skills\"** (skill coaching)\n"
        "• **\"Go to Roadmap\"** or **\"Open Skill Gap\"** (guided navigation)\n"
        "• **\"Interview prep\"** or **\"How is score calculated?\"**",
        "welcome",
        data,
        False,
        mode,
        None,
        None,
    )
