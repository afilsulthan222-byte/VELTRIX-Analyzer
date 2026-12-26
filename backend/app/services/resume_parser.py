"""Deterministic PDF/DOCX text extraction and section parsing service.

Uses PyMuPDF (fitz) for PDF and python-docx for DOCX. Never executes uploaded
files and honestly reports unreadable or scanned files with no selectable text.
"""

from __future__ import annotations

import io
import re
from typing import Any, Dict, List

from app.core.skill_dictionary import detect_skills_in_text


class ResumeParseError(ValueError):
    """Raised when an uploaded file cannot be safely parsed."""


ALLOWED_EXTENSIONS = {".pdf", ".docx"}

SECTION_HEADERS = {
    "summary": re.compile(r"^(professional\s+)?(summary|objective|profile|about(\s+me)?)$", re.I),
    "education": re.compile(r"^(education|academic(\s+background)?|qualifications)$", re.I),
    "skills": re.compile(r"^(technical\s+)?(skills|competencies|technologies|tech\s+stack)$", re.I),
    "projects": re.compile(r"^(academic\s+|personal\s+)?projects?$", re.I),
    "experience": re.compile(r"^(work\s+|internship\s+)?(experience|internships?|employment)$", re.I),
    "certifications": re.compile(r"^(certifications?|certificates?|licenses?|courses?)$", re.I),
    "achievements": re.compile(r"^(achievements?|awards?|honors?|activities)$", re.I),
}


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    """Extract plain text from PDF or DOCX bytes."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        try:
            import fitz  # PyMuPDF
        except ImportError as exc:
            raise ResumeParseError("PyMuPDF (pymupdf) is not installed on the backend.") from exc
        try:
            doc = fitz.open(stream=content, filetype="pdf")
            try:
                pages = [page.get_text("text") for page in doc]
            finally:
                doc.close()
            text = "\n".join(pages).strip()
        except Exception as exc:
            raise ResumeParseError("Unable to read PDF file. Ensure it is a valid, unencrypted PDF.") from exc
    elif lower.endswith(".docx"):
        try:
            from docx import Document
        except ImportError as exc:
            raise ResumeParseError("python-docx is not installed on the backend.") from exc
        try:
            document = Document(io.BytesIO(content))
            parts = [p.text for p in document.paragraphs if p.text.strip()]
            for table in document.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        parts.append(row_text)
            text = "\n".join(parts).strip()
        except Exception as exc:
            raise ResumeParseError("Unable to read DOCX file. Ensure it is a valid Word document.") from exc
    else:
        raise ResumeParseError("Unsupported file type. Upload a .pdf or .docx file only.")

    if len(text) < 20:
        raise ResumeParseError(
            "No readable text was found in this file. If it is a scanned image PDF, "
            "upload a text-based PDF/DOCX or enter details in the Resume Builder."
        )
    return text


def split_sections(text: str) -> Dict[str, str]:
    """Segment raw resume text into named sections via header regexes."""
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        cleaned = line.rstrip(":-–— ").strip()
        matched_section = None
        if len(cleaned) <= 40:
            for key, pattern in SECTION_HEADERS.items():
                if pattern.match(cleaned):
                    matched_section = key
                    break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)

    return {k: "\n".join(v) for k, v in sections.items()}


def compute_completion_pct(data: Dict[str, Any]) -> int:
    """Compute transparent 0–100 resume completion percentage across 7 core blocks."""
    checks = [
        bool((data.get("personal_info") or {}).get("email") or (data.get("personal_info") or {}).get("full_name")),
        bool((data.get("summary") or "").strip()),
        bool(data.get("education")),
        bool(data.get("technical_skills")),
        bool(data.get("projects")),
        bool(data.get("experience")),
        bool(data.get("certifications")),
    ]
    return round(sum(checks) / len(checks) * 100)


def parse_resume_text_structured(raw_text: str) -> Dict[str, Any]:
    """Extract structured resume fields, evidence snippets, and improvement notes."""
    sections = split_sections(raw_text)
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw_text)
    phone_match = re.search(r"(?:\+?\d[\d\s\-()]{8,16}\d)", raw_text)

    header_lines = [l.strip() for l in sections.get("header", "").splitlines() if l.strip()]
    guessed_name = ""
    if header_lines and "@" not in header_lines[0] and len(header_lines[0]) < 60:
        guessed_name = header_lines[0]

    # Separate skills claimed in the skills section vs proven in projects/experience/certs
    all_evidence = detect_skills_in_text(raw_text)
    proof_text = "\n".join(
        [
            sections.get("projects", ""),
            sections.get("experience", ""),
            sections.get("certifications", ""),
        ]
    )
    proof_evidence = detect_skills_in_text(proof_text)

    education_lines = [l for l in sections.get("education", "").splitlines() if l.strip()]
    project_lines = [l for l in sections.get("projects", "").splitlines() if l.strip()]
    experience_lines = [l for l in sections.get("experience", "").splitlines() if l.strip()]
    cert_lines = [l for l in sections.get("certifications", "").splitlines() if l.strip()]
    ach_lines = [l for l in sections.get("achievements", "").splitlines() if l.strip()]

    education = [{"institution": l, "degree": "", "field_of_study": "", "start_year": "", "end_year": "", "grade": ""} for l in education_lines[:6]]
    projects = [{"title": l[:120], "description": l, "tech_stack": "", "link": ""} for l in project_lines[:8]]
    experience = [{"role": l[:120], "company": "", "duration": "", "description": l} for l in experience_lines[:8]]
    certifications = [{"name": l[:140], "issuer": "", "year": ""} for l in cert_lines[:8]]

    missing_sections: List[str] = []
    recommendations: List[str] = []
    if not sections.get("summary"):
        missing_sections.append("Summary")
        recommendations.append("Add a 2–3 line professional summary highlighting your degree and target role.")
    if not projects:
        missing_sections.append("Projects")
        recommendations.append("Add at least 1–2 concrete projects so your skills have supporting evidence.")
    if not experience:
        missing_sections.append("Experience / Internships")
        recommendations.append("Include internships, lab work, or open-source roles if you have them.")
    if not certifications:
        missing_sections.append("Certifications")
        recommendations.append("List verified coursework or certifications relevant to your target role.")
    if not email_match:
        missing_sections.append("Contact Email")
        recommendations.append("Include a professional email address in your header.")

    unproven = sorted(set(all_evidence.keys()) - set(proof_evidence.keys()))
    if unproven:
        recommendations.append(
            f"Skills mentioned without project/experience evidence: {', '.join(unproven[:6])}. "
            "Add concrete examples showing how you used them."
        )

    personal_info = {
        "full_name": guessed_name,
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(0) if phone_match else "",
    }
    structured = {
        "personal_info": personal_info,
        "summary": sections.get("summary", "")[:1500],
        "technical_skills": sorted(all_evidence.keys()),
        "soft_skills": [s for s in ["Communication"] if s in all_evidence],
        "achievements": ach_lines[:8],
        "education": education,
        "projects": projects,
        "experience": experience,
        "certifications": certifications,
        "extracted_evidence": all_evidence,
        "proof_backed_skills": sorted(proof_evidence.keys()),
        "missing_sections": missing_sections,
        "recommendations": recommendations,
    }
    structured["completion_pct"] = compute_completion_pct(structured)
    return structured
