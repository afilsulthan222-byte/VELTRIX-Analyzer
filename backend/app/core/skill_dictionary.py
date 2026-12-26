"""Curated canonical skill dictionary with synonyms and category metadata.

Used by deterministic parsing, matching, fallback analysis, and verification
question generation when no external LLM API key is configured.
"""

from __future__ import annotations

import re
from typing import Dict, List, Set, Tuple

# canonical_name -> { category, synonyms, verification_prompt, rubric }
SKILL_CATALOG: Dict[str, Dict[str, object]] = {
    "Python": {
        "category": "Programming",
        "synonyms": ["python", "python3", "py"],
        "question": "Explain the difference between a list, tuple, and dictionary in Python, and give a short example of where you used each in a project.",
        "keywords": ["mutable", "immutable", "key", "value", "hash", "ordered", "lookup", "project"],
    },
    "JavaScript": {
        "category": "Programming",
        "synonyms": ["javascript", "js", "ecmascript", "es6"],
        "question": "How do async/await and Promises handle asynchronous API calls in JavaScript? Give a brief error-handling example.",
        "keywords": ["promise", "async", "await", "try", "catch", "fetch", "resolve", "reject"],
    },
    "TypeScript": {
        "category": "Programming",
        "synonyms": ["typescript", "ts"],
        "question": "What problem does static typing in TypeScript solve compared to plain JavaScript?",
        "keywords": ["type", "interface", "compile", "error", "autocomplete", "safety"],
    },
    "Java": {
        "category": "Programming",
        "synonyms": ["java", "core java", "jdk"],
        "question": "Describe the difference between an interface and an abstract class in Java.",
        "keywords": ["interface", "abstract", "inherit", "implement", "multiple", "method"],
    },
    "C++": {
        "category": "Programming",
        "synonyms": ["c++", "cpp"],
        "question": "Explain pointers vs references in C++ and when you would choose one over the other.",
        "keywords": ["pointer", "reference", "null", "memory", "address", "reassign"],
    },
    "SQL": {
        "category": "Database",
        "synonyms": ["sql", "structured query language", "mysql", "sqlite", "postgres", "postgresql"],
        "question": "Explain the difference between INNER JOIN and LEFT JOIN in SQL using two related tables (e.g., users and resumes).",
        "keywords": ["inner", "left", "match", "null", "rows", "table", "foreign key", "id"],
    },
    "React": {
        "category": "Frontend",
        "synonyms": ["react", "reactjs", "react.js"],
        "question": "How do useState and useEffect work together in React when fetching data from an API?",
        "keywords": ["state", "effect", "render", "dependency", "api", "mount", "cleanup"],
    },
    "HTML": {
        "category": "Frontend",
        "synonyms": ["html", "html5", "semantic html"],
        "question": "Why should you use semantic HTML elements like <main>, <nav>, and <section> instead of only <div> tags?",
        "keywords": ["accessibility", "screen reader", "seo", "structure", "meaning"],
    },
    "CSS": {
        "category": "Frontend",
        "synonyms": ["css", "css3", "flexbox", "css grid"],
        "question": "When would you choose CSS Flexbox vs CSS Grid for a responsive layout?",
        "keywords": ["one-dimensional", "two-dimensional", "row", "column", "grid", "flex", "layout"],
    },
    "Tailwind CSS": {
        "category": "Frontend",
        "synonyms": ["tailwind", "tailwindcss", "tailwind css"],
        "question": "What are the advantages and trade-offs of utility-first CSS with Tailwind compared to writing custom stylesheets?",
        "keywords": ["utility", "consistent", "responsive", "bundle", "readability", "class"],
    },
    "FastAPI": {
        "category": "Backend",
        "synonyms": ["fastapi", "fast api"],
        "question": "How does FastAPI use Pydantic models for request validation and automatic API documentation?",
        "keywords": ["pydantic", "validation", "schema", "openapi", "swagger", "422", "type"],
    },
    "Node.js": {
        "category": "Backend",
        "synonyms": ["node", "nodejs", "node.js", "express", "expressjs"],
        "question": "What does Node.js's non-blocking event loop mean for handling concurrent HTTP requests?",
        "keywords": ["event loop", "async", "non-blocking", "i/o", "single-threaded", "concurrent"],
    },
    "REST APIs": {
        "category": "Backend",
        "synonyms": ["rest", "rest api", "rest apis", "restful", "http api"],
        "question": "Compare HTTP GET, POST, PUT, and DELETE methods and typical status codes returned by a REST API.",
        "keywords": ["get", "post", "put", "delete", "200", "201", "400", "401", "404", "idempotent"],
    },
    "Git": {
        "category": "Tooling",
        "synonyms": ["git", "github", "version control", "gitlab"],
        "question": "Describe the Git workflow for developing a feature on a branch and merging it safely into main.",
        "keywords": ["branch", "commit", "pull request", "merge", "conflict", "push", "checkout"],
    },
    "Docker": {
        "category": "DevOps",
        "synonyms": ["docker", "container", "containers", "dockerfile"],
        "question": "What is the difference between a Docker image and a Docker container, and why use Docker for deployment?",
        "keywords": ["image", "container", "isolated", "reproducible", "dockerfile", "run"],
    },
    "Data Structures & Algorithms": {
        "category": "CS Fundamentals",
        "synonyms": ["dsa", "data structures", "algorithms", "leetcode", "problem solving"],
        "question": "When would you use a hash map instead of a sorted array, and what are their time complexities for lookup?",
        "keywords": ["o(1)", "o(log n)", "binary search", "hash", "lookup", "trade-off", "memory"],
    },
    "Machine Learning": {
        "category": "AI & Data",
        "synonyms": ["machine learning", "ml", "scikit-learn", "sklearn", "supervised learning"],
        "question": "Explain overfitting in machine learning and two concrete ways to detect and reduce it.",
        "keywords": ["overfit", "validation", "test", "regularization", "cross-validation", "dropout", "variance"],
    },
    "Pandas": {
        "category": "AI & Data",
        "synonyms": ["pandas", "dataframe", "numpy"],
        "question": "How would you handle missing values and duplicate rows in a Pandas DataFrame before analysis?",
        "keywords": ["dropna", "fillna", "isna", "drop_duplicates", "impute", "clean"],
    },
    "Testing": {
        "category": "Quality",
        "synonyms": ["pytest", "unit testing", "unit test", "testing", "jest", "automated testing"],
        "question": "What is the difference between a unit test and an integration test? Give an example from a web app.",
        "keywords": ["unit", "integration", "isolated", "api", "database", "mock", "endpoint"],
    },
    "LangChain": {
        "category": "AI & Data",
        "synonyms": ["langchain", "langgraph", "agentic ai", "llm"],
        "question": "Why use a structured state graph (like LangGraph) instead of a single unstructured prompt when building multi-step workflows?",
        "keywords": ["state", "node", "edge", "conditional", "deterministic", "testable", "review"],
    },
    "Communication": {
        "category": "Soft Skills",
        "synonyms": ["communication", "presentation", "teamwork", "collaboration", "leadership"],
        "question": "Describe a time you explained a technical concept or bug to a teammate with less context.",
        "keywords": ["example", "clear", "team", "feedback", "resolved", "result"],
    },
    "Linux": {
        "category": "DevOps",
        "synonyms": ["linux", "bash", "shell", "command line", "cli"],
        "question": "Name three Linux commands you use to inspect files, running processes, or logs.",
        "keywords": ["ls", "grep", "ps", "tail", "cat", "chmod", "logs", "find"],
    },
    # Mechanical, Civil, Electrical, Data & Commerce universal domain skills
    "CAD": {"category": "Mechanical Engineering", "synonyms": ["cad", "solidworks", "autocad", "catia", "creo"], "question": "Explain parametric modeling in CAD.", "keywords": ["constraint", "dimension", "assembly", "sketch"]},
    "Thermodynamics": {"category": "Mechanical Engineering", "synonyms": ["thermodynamics", "heat transfer"], "question": "State the first and second laws of thermodynamics.", "keywords": ["energy", "entropy", "heat", "work"]},
    "Fluid Mechanics": {"category": "Mechanical Engineering", "synonyms": ["fluid mechanics", "hydraulics", "cfd"], "question": "What does Reynolds number indicate?", "keywords": ["laminar", "turbulent", "viscosity", "flow"]},
    "Machine Design": {"category": "Mechanical Engineering", "synonyms": ["machine design", "engineering mechanics", "manufacturing"], "question": "Explain factor of safety in machine design.", "keywords": ["stress", "load", "failure", "safety"]},
    "Structural Engineering": {"category": "Civil Engineering", "synonyms": ["structural engineering", "structural analysis", "staad.pro", "revit"], "question": "Compare shear force and bending moment.", "keywords": ["beam", "load", "shear", "moment"]},
    "Surveying": {"category": "Civil Engineering", "synonyms": ["surveying", "geotechnical engineering", "quantity surveying", "construction technology", "building materials"], "question": "What is leveling in surveying?", "keywords": ["elevation", "benchmark", "level", "site"]},
    "Circuit Theory": {"category": "Electrical & Electronics", "synonyms": ["circuit theory", "electrical machines", "power systems", "analog electronics", "digital electronics"], "question": "State Kirchhoff's voltage and current laws.", "keywords": ["loop", "node", "current", "voltage"]},
    "Embedded Systems": {"category": "Electrical & Electronics", "synonyms": ["embedded systems", "microcontrollers", "arduino", "vlsi", "pcb design", "matlab"], "question": "How do interrupts help microcontrollers?", "keywords": ["interrupt", "isr", "timer", "latency"]},
    "Statistics": {"category": "Data Science & AI", "synonyms": ["statistics", "probability", "hypothesis testing"], "question": "What is a p-value?", "keywords": ["null", "significance", "distribution"]},
    "Data Visualization": {"category": "Data Science & AI", "synonyms": ["data visualization", "matplotlib", "seaborn", "plotly", "power bi", "tableau"], "question": "How do you choose the right chart type?", "keywords": ["trend", "distribution", "comparison", "clarity"]},
    "Accounting": {"category": "Business & Commerce", "synonyms": ["accounting", "financial management", "financial analysis", "economics"], "question": "Explain the difference between revenue and cash flow.", "keywords": ["accrual", "cash", "income", "balance"]},
    "Excel": {"category": "Business & Commerce", "synonyms": ["excel", "spreadsheets", "business analytics", "marketing", "business communication", "management"], "question": "How do Pivot Tables summarize data?", "keywords": ["aggregate", "filter", "rows", "columns"]},
}


def build_synonym_patterns() -> List[Tuple[str, re.Pattern[str]]]:
    """Compile boundary-safe regex patterns sorted longest-first."""
    entries: List[Tuple[int, str, re.Pattern[str]]] = []
    for canonical, meta in SKILL_CATALOG.items():
        for syn in meta["synonyms"]:  # type: ignore[index]
            escaped = re.escape(syn)
            # Handle symbols like C++ / Node.js where \b fails at the trailing char
            pattern = re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)
            entries.append((len(syn), canonical, pattern))
    entries.sort(key=lambda item: item[0], reverse=True)
    return [(canonical, pattern) for _, canonical, pattern in entries]


COMPILED_PATTERNS = build_synonym_patterns()


def detect_skills_in_text(text: str) -> Dict[str, List[str]]:
    """Return canonical skill -> matching evidence sentences from raw text."""
    if not text or not text.strip():
        return {}

    sentences = [
        segment.strip()
        for segment in re.split(r"[\n\r]+|(?<=[.!?])\s+", text)
        if segment.strip()
    ]
    found: Dict[str, List[str]] = {}
    seen_snippets: Dict[str, Set[str]] = {}

    for sentence in sentences:
        for canonical, pattern in COMPILED_PATTERNS:
            if pattern.search(sentence):
                bucket = found.setdefault(canonical, [])
                seen = seen_snippets.setdefault(canonical, set())
                snippet = sentence[:240]
                if snippet not in seen:
                    seen.add(snippet)
                    bucket.append(snippet)

    return found


def get_skill_meta(skill_name: str) -> Dict[str, object]:
    """Look up canonical metadata case-insensitively, returning a safe default."""
    target = skill_name.strip().lower()
    for canonical, meta in SKILL_CATALOG.items():
        if canonical.lower() == target or target in [s.lower() for s in meta["synonyms"]]:  # type: ignore[index]
            return {"canonical": canonical, **meta}
    return {
        "canonical": skill_name.strip(),
        "category": "General",
        "synonyms": [target],
        "question": f"Describe a concrete project, task, or exercise where you applied {skill_name.strip()} and what outcome you achieved.",
        "keywords": ["project", "built", "used", "result", "learned", "tested"],
    }
