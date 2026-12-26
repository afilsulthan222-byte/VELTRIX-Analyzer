"""VELA — Futuristic Robotic Career Intelligence Assistant (Python Finite-State Machine).

Explicit Named FSM States:
  GREETING | GENERAL_GUIDANCE | CAREER_SELECTION | CAREER_DETAILS |
  RESUME_INTAKE | RESUME_ANALYSIS | SKILL_ANALYSIS | SCORING_EXPLANATION |
  ROADMAP_GUIDANCE | MONTHLY_LEARNING | PROJECT_GUIDANCE | INTERVIEW_PRACTICE |
  LEARNING_RESOURCES | FALLBACK

Supports:
- Guided navigation & structured action buttons
- 14-field step-by-step Resume Intake with validation & field editing
- Interactive one-question-at-a-time Mock Interviews (HR, Technical, Project)
- Multi-Career exploration, Month 1..12 lookup, Project & Academic guidance
- English and Tamil bilingual conversations
- Zero external paid AI APIs required (100% deterministic Python FSM)
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

INTAKE_STEPS: List[Tuple[str, str, str]] = [
    ("full_name", "Full Name", "Let's build your professional resume step by step! First, what is your **full name**?"),
    ("email", "Email", "Great! What **email address** should appear on your resume?"),
    ("phone", "Phone Number", "What is your **phone number**? (Or type 'skip' if you prefer not to share it.)"),
    ("qualification", "Qualification", "What **educational qualification / degree** are you pursuing or have completed (e.g., B.Tech CSE AI & DS)?"),
    ("college", "College / University", "Which **college or university** do you attend (or graduated from)?"),
    ("department", "Department", "Which **department or specialization** (e.g., Computer Science, Mechanical, Commerce)?"),
    ("graduation_year", "Graduation Year", "What is your expected or completed **graduation year** (e.g., 2027)?"),
    ("technical_skills", "Technical Skills", "Which **technical skills** have you learned? Separate them with commas."),
    ("programming_languages", "Programming Languages", "Which **programming languages** do you know (or type 'none yet')?"),
    ("projects", "Projects", "Briefly describe your best **project** (title + what you built + tools used), or type 'none yet'."),
    ("internships", "Internships", "Do you have any **internships**? Share role, company, and what you did (or type 'none yet')."),
    ("experience", "Work Experience", "Any other **work, research, or club experience**? (Or type 'none yet'.)"),
    ("certifications", "Certifications", "List any relevant **certifications or completed courses** (or type 'none yet')."),
    ("career_interests", "Career Interests", "Finally, what **target job role or career interest** are you aiming for?"),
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
    (["universal scoring", "scoring page", "open scoring", "view my score"], "/scoring", "Universal Scoring Engine"),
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
    "qualification": "qualification",
    "degree": "qualification",
    "education": "qualification",
    "college": "college",
    "university": "college",
    "department": "department",
    "branch": "department",
    "year": "graduation_year",
    "graduation year": "graduation_year",
    "technical skills": "technical_skills",
    "skills": "technical_skills",
    "languages": "programming_languages",
    "programming languages": "programming_languages",
    "projects": "projects",
    "internships": "internships",
    "experience": "experience",
    "certifications": "certifications",
    "career interests": "career_interests",
    "target role": "career_interests",
}

INTERVIEW_BANK: List[Dict[str, Any]] = [
    {
        "category": "HR",
        "question": "Tell me about yourself and why you are interested in this career path.",
        "keywords": ["study", "b.tech", "degree", "project", "skill", "learn", "interest", "goal"],
        "sample": "Structure your answer as Present (degree/skills) -> Past (1 concrete project/internship) -> Future (why this role fits your goals).",
    },
    {
        "category": "Project",
        "question": "Walk me through your best project: what problem did it solve, which tools did you use, and how did you test it?",
        "keywords": ["problem", "built", "used", "api", "database", "test", "result", "learned"],
        "sample": "State the user problem clearly, list 2–3 core tools, mention one bug or challenge you solved, and explain how you verified it works.",
    },
    {
        "category": "Technical",
        "question": "Explain the difference between a list/array and a hash map/dictionary, and when you would choose each.",
        "keywords": ["order", "index", "key", "value", "o(1)", "lookup", "hash", "fast"],
        "sample": "Use a list when order/indexing matters; use a hash map/dictionary for fast O(1) average key-value lookups.",
    },
    {
        "category": "Technical",
        "question": "How do you validate user inputs and handle errors safely in an API or web form?",
        "keywords": ["validate", "schema", "pydantic", "status", "400", "422", "error", "sanitize"],
        "sample": "Validate types, lengths, and ranges on both client and backend (e.g., Pydantic schemas returning 400/422) and never expose raw stack traces.",
    },
    {
        "category": "HR",
        "question": "Describe a time you got stuck on a difficult bug or topic. How did you debug and solve it?",
        "keywords": ["debug", "log", "reproduce", "test", "read", "fixed", "learned"],
        "sample": "Explain how you reproduced the issue, checked logs/docs systematically, tested a hypothesis, and prevented it from recurring.",
    },
]

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
YEAR_RE = re.compile(r"^(19|20)\d{2}$")
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")


def _is_tamil(text: str, data: Dict[str, Any]) -> bool:
    lower = text.lower()
    if "english" in lower and ("speak" in lower or "switch" in lower or "reply" in lower):
        data["language"] = "en"
        return False
    if TAMIL_RE.search(text) or ("tamil" in lower and any(w in lower for w in ["speak", "reply", "in tamil", "switch"])):
        data["language"] = "ta"
        return True
    return data.get("language") == "ta"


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

    return "\n".join(
        [
            "Here is the resume draft I collected (zero qualifications were invented):",
            f"• Name: {fmt('full_name')} | Email: {fmt('email')} | Phone: {fmt('phone')}",
            f"• Education: {fmt('qualification')} — {fmt('college')} ({fmt('department')}, {fmt('graduation_year')})",
            f"• Technical Skills: {fmt('technical_skills')}",
            f"• Languages: {fmt('programming_languages')}",
            f"• Projects: {fmt('projects')}",
            f"• Internships: {fmt('internships')} | Experience: {fmt('experience')}",
            f"• Certifications: {fmt('certifications')}",
            f"• Career Interests: {fmt('career_interests')}",
            "",
            "Reply **'yes'** to save this draft to SQLite, **'edit <field>'** (e.g. 'edit skills') to change anything, or **'no'** to cancel.",
        ]
    )


def _validate_field(field: str, value: str) -> Tuple[bool, Any, Optional[str]]:
    raw = value.strip()
    lower = raw.lower()
    if lower in {"skip", "none", "none yet", "no", "n/a"}:
        if field in {"full_name", "email"}:
            return False, None, f"{FIELD_LABELS[field]} is helpful for a resume header. Please enter a valid {FIELD_LABELS[field].lower()} (or type 'cancel')."
        return True, [] if field in {"technical_skills", "programming_languages"} else "", None
    if field == "email":
        if not EMAIL_RE.match(raw):
            return False, None, "Please enter a valid email address like `name@college.edu`."
        return True, raw.lower(), None
    if field == "phone":
        digits = re.sub(r"\D", "", raw)
        if len(digits) < 7 or len(digits) > 15:
            return False, None, "Please enter a valid phone number (7–15 digits) or type 'skip'."
        return True, raw, None
    if field == "graduation_year":
        if not YEAR_RE.match(raw):
            return False, None, "Please enter a 4-digit year (e.g. `2027`)."
        return True, raw, None
    if field in {"technical_skills", "programming_languages"}:
        items = _split_list(raw)
        if not items:
            return False, None, "Please enter at least one item separated by commas, or type 'none yet'."
        return True, items, None
    return True, raw, None


def _detect_navigation(lower: str) -> Optional[Tuple[str, str]]:
    nav_verb = any(w in lower for w in ["go to", "open", "take me", "navigate", "show me", "visit", "where is"])
    for phrases, route, label in NAVIGATION_INTENTS:
        for phrase in phrases:
            if phrase in lower and (nav_verb or len(phrase.split()) >= 2 or phrase in {"dashboard", "roadmap", "jobs"}):
                return route, label
    return None


def process_vela_message(
    current_state: str,
    collected_data: Dict[str, Any],
    user_message: str,
    user_context: Dict[str, Any],
) -> Tuple[str, str, Dict[str, Any], bool, str, Optional[str], Optional[str], List[Dict[str, str]]]:
    """Advance VELA's Python finite-state machine.

    Returns:
      (reply_text, next_state, updated_data, ready_to_save, mode,
       navigate_to, highlight_label, actions)
    """
    msg = user_message.strip()
    lower = msg.lower()
    data = dict(collected_data or {})
    mode = "python_fsm"
    actions: List[Dict[str, str]] = []
    tamil = _is_tamil(msg, data)

    # Tamil bilingual responses for key intents
    if tamil and TAMIL_RE.search(msg):
        if any(k in msg for k in ["வணக்கம்", "ஹாய்", "உதவி"]):
            return (
                "வணக்கம்! நான் **VELA**, உங்கள் VELTRIX தொழில் வழிகாட்டி. "
                "உங்கள் Resume உருவாக்க, திறன் மதிப்பெண் (Score) பார்க்க, அல்லது 12-மாத கற்றல் திட்டம் (Roadmap) பற்றி என்னிடம் கேட்கலாம்!",
                "GREETING",
                data,
                False,
                mode,
                None,
                None,
                [
                    {"label": "Explore Careers", "route": "/careers"},
                    {"label": "View My Score", "route": "/scoring"},
                ],
            )
        if any(k in msg for k in ["மதிப்பெண்", "ஸ்கோர்", "திறன்"]):
            sr = user_context.get("latest_scoring")
            if sr:
                return (
                    f"உங்கள் **{sr['career_title']}** Skill Match Score: **{sr['skill_match_score']}%**, "
                    f"Career Readiness: **{sr['career_readiness_score']}%**. Universal Scoring பக்கத்தில் முழு விவரத்தையும் பார்க்கலாம்.",
                    "SCORING_EXPLANATION",
                    data,
                    False,
                    mode,
                    "/scoring",
                    "Universal Scoring",
                    [{"label": "Open Universal Scoring", "route": "/scoring"}],
                )
        return (
            "நன்றி! தமிழில் தொடர்ந்து கேளுங்கள் — உங்கள் இலக்கு வேலை (Career), Resume, அல்லது கற்றல் திட்டம் பற்றி உதவ தயாராக இருக்கிறேன். (English-க்கு மாற 'switch to english' என தட்டச்சு செய்யவும்.)",
            "GENERAL_GUIDANCE",
            data,
            False,
            mode,
            None,
            None,
            [{"label": "Explore Careers", "route": "/careers"}],
        )

    # Global cancel / reset commands
    if lower in {"cancel", "stop intake", "exit intake", "stop interview", "exit interview"}:
        return (
            "Okay, paused! Ask me anything about careers, resume tips, scoring, or say **'Interview prep'** anytime.",
            "GREETING",
            data,
            False,
            mode,
            None,
            None,
            [],
        )

    if any(k in lower for k in ["reset", "start over", "new resume", "start intake"]):
        return (
            f"(1/{len(FIELD_ORDER)}) {FIELD_PROMPTS['full_name']}",
            "intake:full_name",
            {},
            False,
            mode,
            None,
            None,
            [],
        )

    # Edit field during resume intake
    edit_match = re.match(r"^(?:edit|change|update|fix)\s+(.+)$", lower)
    if edit_match and (current_state == "confirm_save" or current_state.startswith("intake:") or data.get("full_name")):
        field_key = EDIT_FIELD_ALIASES.get(edit_match.group(1).strip())
        if field_key:
            return (
                f"Sure — let's update **{FIELD_LABELS[field_key]}**. {FIELD_PROMPTS[field_key]}",
                f"edit:{field_key}",
                data,
                False,
                mode,
                None,
                None,
                [],
            )

    # Active Interview Practice Mode (one question at a time + rubric feedback)
    if current_state.startswith("interview:"):
        idx = int(current_state.split(":", 1)[1])
        q_obj = INTERVIEW_BANK[idx % len(INTERVIEW_BANK)]
        matched_kw = [kw for kw in q_obj["keywords"] if kw in lower]
        word_count = len(msg.split())
        score_hint = "Strong structure!" if len(matched_kw) >= 2 and word_count >= 12 else "Good start — try adding a concrete example and measurable outcome."
        next_idx = idx + 1
        if next_idx < len(INTERVIEW_BANK):
            next_q = INTERVIEW_BANK[next_idx]
            reply = (
                f"**Feedback ({q_obj['category']}):** {score_hint}\n"
                f"• **Suggested tip:** {q_obj['sample']}\n\n"
                f"**Next Question ({next_idx + 1}/{len(INTERVIEW_BANK)} — {next_q['category']}):** {next_q['question']}"
            )
            return (
                reply,
                f"interview:{next_idx}",
                data,
                False,
                mode,
                None,
                None,
                [{"label": "Stop Interview", "message": "stop interview"}],
            )
        return (
            f"**Feedback:** {score_hint}\n• **Suggested tip:** {q_obj['sample']}\n\nMock interview session complete! Great practice.",
            "INTERVIEW_PRACTICE",
            data,
            False,
            mode,
            None,
            None,
            [{"label": "Restart Interview", "message": "Interview preparation"}],
        )

    # Active 14-field Resume Intake
    if current_state.startswith("edit:"):
        field = current_state.split(":", 1)[1]
        ok, parsed_val, err = _validate_field(field, msg)
        if not ok:
            return err or "Invalid input.", current_state, data, False, mode, None, None, []
        data[field] = parsed_val
        return f"Updated **{FIELD_LABELS[field]}**!\n\n{_format_summary(data)}", "confirm_save", data, False, mode, None, None, []

    if current_state.startswith("intake:"):
        field = current_state.split(":", 1)[1]
        if field in FIELD_ORDER:
            ok, parsed_val, err = _validate_field(field, msg)
            if not ok:
                return err or "Invalid input.", current_state, data, False, mode, None, None, []
            data[field] = parsed_val
            idx = FIELD_ORDER.index(field)
            if idx + 1 < len(FIELD_ORDER):
                next_field = FIELD_ORDER[idx + 1]
                return f"({idx + 2}/{len(FIELD_ORDER)}) {FIELD_PROMPTS[next_field]}", f"intake:{next_field}", data, False, mode, None, None, []
            return _format_summary(data), "confirm_save", data, False, mode, None, None, []

    if current_state == "confirm_save":
        if lower in {"yes", "y", "save", "confirm", "sure", "ok", "go ahead", "please save"}:
            return (
                "Saved your resume draft and updated your profile! Opening **Resume Builder** so you can review and download as PDF.",
                "RESUME_INTAKE",
                data,
                True,
                mode,
                "/resume-builder",
                "Resume Builder",
                [{"label": "Open Resume Builder", "route": "/resume-builder"}],
            )
        if lower in {"no", "n", "don't save", "cancel"}:
            return "No problem — I didn't save anything. Say **'edit <field>'** or **'reset'** anytime.", "GREETING", data, False, mode, None, None, []
        return "Please reply **'yes'** to save, **'edit <field>'** to adjust, or **'no'** to cancel.", "confirm_save", data, False, mode, None, None, []

    # Start Interview Practice
    if any(k in lower for k in ["interview prep", "mock interview", "interview preparation", "practice interview"]):
        q0 = INTERVIEW_BANK[0]
        return (
            f"Let's run a quick mock interview (one question at a time)! Answer naturally in a few sentences.\n\n"
            f"**Question 1/{len(INTERVIEW_BANK)} ({q0['category']}):** {q0['question']}",
            "interview:0",
            data,
            False,
            mode,
            None,
            None,
            [{"label": "Stop Interview", "message": "stop interview"}],
        )

    # Start Resume Intake
    if any(k in lower for k in ["no resume", "don't have a resume", "help me create a resume", "build my resume", "create my resume"]):
        return (
            f"Of course! Let's create your professional resume step by step.\n(1/{len(FIELD_ORDER)}) {FIELD_PROMPTS['full_name']}",
            "intake:full_name",
            {},
            False,
            mode,
            None,
            None,
            [],
        )

    # Scoring & Academic Q&A
    if any(k in lower for k in ["why is my", "score low", "explain my score", "scoring result", "view my score"]):
        sr = user_context.get("latest_scoring")
        if sr:
            missing_list = [b["skill_name"] for b in sr.get("skill_breakdown", []) if b["status"] == "Missing"]
            unv_list = [b["skill_name"] for b in sr.get("skill_breakdown", []) if b["status"] == "Unverified"]
            return (
                f"Your **{sr['career_title']}** Skill Match Score is **{sr['skill_match_score']}%** (`{sr['formula_note']}`) and Career Readiness is **{sr['career_readiness_score']}%**.\n"
                f"• **Missing skills:** {', '.join(missing_list[:5]) or 'none'}\n"
                f"• **Unverified skills:** {', '.join(unv_list[:5]) or 'none'}",
                "SCORING_EXPLANATION",
                data,
                False,
                mode,
                None,
                None,
                [
                    {"label": "Improve My Skills", "route": "/scoring"},
                    {"label": "View Full Analysis", "route": "/skill-gap"},
                ],
            )
        return (
            "You haven't run a Universal Score yet. Open **Universal Scoring** to select your career and calculate your real score.",
            "SCORING_EXPLANATION",
            data,
            False,
            mode,
            "/scoring",
            "Universal Scoring",
            [{"label": "Open Universal Scoring", "route": "/scoring"}],
        )

    if any(k in lower for k in ["improve my score", "how can i improve"]):
        sr = user_context.get("latest_scoring")
        if sr and sr.get("recommendations"):
            lines = [f"• **{r['skill_name']}** ({r['status']}): {r['action']}" for r in sr["recommendations"][:4]]
            return (
                f"Top ways to improve your **{sr['career_title']}** score:\n" + "\n".join(lines),
                "SCORING_EXPLANATION",
                data,
                False,
                mode,
                None,
                None,
                [{"label": "Improve My Skills", "route": "/scoring"}],
            )

    if any(k in lower for k in ["strongest subject", "weakest subject", "my subjects", "academic score"]):
        acad = user_context.get("academic_summary")
        if acad and acad.get("strongest"):
            return (
                f"From your entered academic marks:\n"
                f"• **Strongest:** {acad['strongest']['subject_name']} ({acad['strongest']['percentage']}%)\n"
                f"• **Overall Academic %:** {acad['overall']}%\n"
                f"• **Needs focus:** {acad['weakest']['subject_name']} ({acad['weakest']['percentage']}%)",
                "GENERAL_GUIDANCE",
                data,
                False,
                mode,
                None,
                None,
                [{"label": "Open Academic Subjects", "route": "/scoring"}],
            )
        return (
            "No academic subject marks entered yet. Open **Universal Scoring → Academic Subjects** to enter your marks.",
            "GENERAL_GUIDANCE",
            data,
            False,
            mode,
            "/scoring",
            "Academic Assessment",
            [{"label": "Enter Academic Marks", "route": "/scoring"}],
        )

    # Multi-Career selection & explanation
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
                f"about {c_title_lower}",
            ]
        ):
            data["selected_career_id"] = c["id"]
            data["selected_career_slug"] = c["slug"]
            data["selected_career_title"] = c["title"]
            skills_preview = ", ".join((c.get("required_skills") or [])[:6])
            reply = (
                f"Great choice! **{c['title']}** ({c['category']} • {c['difficulty']}): {c['description']}\n\n"
                f"• **Core Skills:** {skills_preview}\n"
                "I've set this as your active career context and can guide you through its 12-month roadmap!"
            )
            return (
                reply,
                "CAREER_SELECTION",
                data,
                False,
                mode,
                f"/careers/{c['slug']}/roadmap",
                f"{c['title']} Roadmap",
                [
                    {"label": f"Start {c['title']} Roadmap", "route": f"/careers/{c['slug']}/roadmap"},
                    {"label": "View Career Details", "route": f"/careers/{c['slug']}"},
                ],
            )

    # Month N or "What should I learn this month?"
    month_match = re.search(r"\bmonth\s+(\d{1,2})\b", lower)
    if month_match or any(k in lower for k in ["what should i learn this month", "current month", "this month", "next task"]):
        active_career = user_context.get("active_career")
        if active_career:
            req_month = int(month_match.group(1)) if month_match else active_career["current_month"]
            req_month = max(1, min(12, req_month))
            months_map = active_career.get("months_map") or {}
            m_info = months_map.get(req_month)
            if m_info:
                tasks_txt = "\n".join(f"• {t}" for t in m_info["tasks"][:4])
                return (
                    f"In **{active_career['title']} — Month {req_month}: {m_info['title']}**:\n"
                    f"• **Topics:** {', '.join(m_info['topics'][:4])}\n"
                    f"• **Key tasks:**\n{tasks_txt}",
                    "MONTHLY_LEARNING",
                    data,
                    False,
                    mode,
                    None,
                    None,
                    [
                        {"label": "View This Month", "route": f"/careers/{active_career['slug']}/months/{req_month}"},
                        {"label": "View Full Roadmap", "route": f"/careers/{active_career['slug']}/roadmap"},
                    ],
                )
        return (
            "Pick a career first so I can show your exact monthly plan! Say **\"I want to become a Data Scientist\"** or browse all 20 careers.",
            "ROADMAP_GUIDANCE",
            data,
            False,
            mode,
            "/careers",
            "Explore Careers",
            [{"label": "Explore Careers", "route": "/careers"}],
        )

    # Project Guidance
    if any(k in lower for k in ["recommend project", "what project", "practical project", "project ideas"]):
        active_career = user_context.get("active_career")
        if active_career and active_career.get("projects"):
            p_lines = "\n".join(f"• **{p}**" for p in active_career["projects"][:4])
            return (
                f"Recommended practical projects for **{active_career['title']}**:\n{p_lines}",
                "PROJECT_GUIDANCE",
                data,
                False,
                mode,
                f"/careers/{active_career['slug']}/projects",
                "Career Projects",
                [{"label": "Open Career Projects", "route": f"/careers/{active_career['slug']}/projects"}],
            )
        return (
            "Select a career in **Explore Careers** to unlock its 4 practical portfolio projects with implementation steps!",
            "PROJECT_GUIDANCE",
            data,
            False,
            mode,
            "/careers",
            "Explore Careers",
            [{"label": "Explore Careers", "route": "/careers"}],
        )

    # Career Recommendations
    if any(k in lower for k in ["which career is suitable", "which career suits", "recommend a career", "find my career", "best career for me"]):
        recs = user_context.get("career_recommendations") or []
        if recs:
            top_lines = "\n".join(f"• **{r['title']}** ({r['match_percentage']}% match) — {r['explanation']}" for r in recs[:3])
            return (
                f"Based on your profile, here are your top career matches:\n{top_lines}",
                "CAREER_SELECTION",
                data,
                False,
                mode,
                "/careers",
                "Explore Careers",
                [{"label": "Explore Careers", "route": "/careers"}],
            )

    # Task completion confirmation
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
                    f"Found task **{target['task_name']}** in {active_career['title']}. Mark it completed in SQLite? (Reply **'confirm task'** or **'no'**)",
                    "confirm_task_complete",
                    data,
                    False,
                    mode,
                    None,
                    None,
                    [{"label": "Confirm Task", "message": "confirm task"}],
                )

    if current_state == "confirm_task_complete":
        if lower in {"confirm task", "yes", "y", "confirm", "ok"} and data.get("pending_complete_task_id"):
            task_name = data.get("pending_complete_task_name", "task")
            data["confirmed_task_id"] = data.pop("pending_complete_task_id")
            data.pop("pending_complete_task_name", None)
            return f"Marked **{task_name}** as completed and updated your career progress!", "ROADMAP_GUIDANCE", data, False, mode, None, None, []
        data.pop("pending_complete_task_id", None)
        data.pop("pending_complete_task_name", None)
        return "Okay, left that task unchanged.", "ROADMAP_GUIDANCE", data, False, mode, None, None, []

    # Navigation intents
    nav = _detect_navigation(lower)
    if nav:
        route, label = nav
        return f"Opening **{label}** for you!", "GENERAL_GUIDANCE", data, False, mode, route, label, [{"label": f"Go to {label}", "route": route}]

    # Skill analysis / gaps / context-aware fallback
    if any(k in lower for k in ["check my skills", "skill gap", "my skills", "analyse my skills"]):
        skills = user_context.get("skills") or []
        missing = user_context.get("missing_gaps") or []
        return (
            f"**Your recorded skills ({len(skills)}):** {', '.join(skills[:8]) or 'none yet'}.\n"
            f"**Priority missing skills:** {', '.join(missing[:5]) or 'run a Skill Gap Check to detect'}.",
            "SKILL_ANALYSIS",
            data,
            False,
            mode,
            None,
            None,
            [{"label": "Check Skill Gaps", "route": "/skill-gap"}, {"label": "Universal Scoring", "route": "/scoring"}],
        )

    return (
        "Hello! I'm VELA, your transparent **Python finite-state machine** career assistant (English & தமிழ் supported). "
        "Choose a quick action below or ask me about careers, your score, resumes, Month 1–12 roadmaps, projects, or mock interviews!",
        "FALLBACK",
        data,
        False,
        mode,
        None,
        None,
        [
            {"label": "Explore Careers", "route": "/careers"},
            {"label": "View My Score", "route": "/scoring"},
        ],
    )
