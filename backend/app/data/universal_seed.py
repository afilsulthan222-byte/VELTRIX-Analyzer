"""Universal Academic Domains, Degrees, Departments, Subjects & Career Scoring Profiles seeder."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.entities import (
    AcademicDomain,
    AcademicSubject,
    Career,
    Degree,
    Department,
    ScoringProfile,
)

DEFAULT_READINESS_WEIGHTS = {
    "technical_skills": 0.35,
    "academic_knowledge": 0.20,
    "practical_projects": 0.20,
    "experience": 0.10,
    "certifications": 0.05,
    "professional_skills": 0.10,
}

UNIVERSAL_DOMAINS = [
    (
        "Computer Science & IT",
        "Software engineering, systems, networks, cloud, and web technologies.",
        ["Python", "Java", "C", "C++", "JavaScript", "HTML", "CSS", "React", "Node.js", "SQL", "Database Management", "Data Structures", "Operating Systems", "Computer Networks", "Software Engineering", "Cloud Computing", "Artificial Intelligence", "Machine Learning", "Cybersecurity"],
    ),
    (
        "Mechanical Engineering",
        "Mechanics, thermal sciences, manufacturing, CAD, and robotics.",
        ["Engineering Mechanics", "Thermodynamics", "Fluid Mechanics", "Manufacturing Technology", "CAD", "SolidWorks", "AutoCAD", "Machine Design", "Robotics", "Industrial Engineering"],
    ),
    (
        "Civil Engineering",
        "Structural analysis, surveying, geotech, construction, and BIM.",
        ["Structural Engineering", "Surveying", "Construction Technology", "Building Materials", "Geotechnical Engineering", "AutoCAD", "STAAD.Pro", "Revit", "Quantity Surveying"],
    ),
    (
        "Electrical & Electronics Engineering",
        "Circuits, power systems, machines, embedded systems, and VLSI.",
        ["Electrical Machines", "Power Systems", "Circuit Theory", "Digital Electronics", "Analog Electronics", "Embedded Systems", "Microcontrollers", "MATLAB", "PCB Design", "VLSI"],
    ),
    (
        "Data Science & Artificial Intelligence",
        "Mathematics, statistics, data pipelines, ML, deep learning, and GenAI.",
        ["Mathematics", "Statistics", "Python", "NumPy", "Pandas", "SQL", "Data Visualization", "Machine Learning", "Deep Learning", "NLP", "Generative AI", "PyTorch", "TensorFlow"],
    ),
    (
        "Business & Commerce",
        "Accounting, finance, economics, analytics, marketing, and management.",
        ["Accounting", "Financial Management", "Economics", "Business Analytics", "Marketing", "Business Communication", "Excel", "Power BI", "Financial Analysis", "Management"],
    ),
    (
        "Sciences, Arts & Healthcare",
        "Mathematics, physics, chemistry, biology, biotech, agriculture, design & humanities.",
        ["Mathematics", "Physics", "Chemistry", "Biology", "Biotechnology", "Agriculture", "Healthcare Basics", "Research Writing", "Design Thinking", "Communication"],
    ),
]

DEGREES_SEED = [
    ("B.E. / B.Tech", "Undergraduate"),
    ("B.Sc", "Undergraduate"),
    ("B.Com / BBA", "Undergraduate"),
    ("B.A. / B.Des", "Undergraduate"),
    ("M.E. / M.Tech / MCA", "Postgraduate"),
]

DEPARTMENTS_AND_SUBJECTS = [
    ("Computer Science & IT", "B.E. / B.Tech", "B.E. Computer Science", ["Programming", "Data Structures", "Database Management", "Operating Systems", "Computer Networks", "Software Engineering", "Mathematics"]),
    ("Data Science & Artificial Intelligence", "B.E. / B.Tech", "B.Tech AI & Data Science", ["Python Programming", "Probability & Statistics", "Linear Algebra", "Database Management", "Machine Learning", "Deep Learning", "Data Visualization"]),
    ("Mechanical Engineering", "B.E. / B.Tech", "B.E. Mechanical", ["Engineering Mechanics", "Thermodynamics", "Fluid Mechanics", "Manufacturing Technology", "Machine Design", "CAD & SolidWorks"]),
    ("Civil Engineering", "B.E. / B.Tech", "B.E. Civil", ["Structural Engineering", "Surveying", "Geotechnical Engineering", "Construction Materials", "AutoCAD & Drafting", "Construction Technology"]),
    ("Electrical & Electronics Engineering", "B.E. / B.Tech", "B.E. Electrical & Electronics", ["Circuit Theory", "Electrical Machines", "Power Systems", "Control Systems", "Digital Electronics", "Embedded Systems"]),
    ("Business & Commerce", "B.Com / BBA", "B.Com / BBA Commerce", ["Financial Accounting", "Financial Management", "Micro & Macro Economics", "Business Analytics", "Marketing Management", "Excel & Financial Modeling"]),
    ("Sciences, Arts & Healthcare", "B.Sc", "B.Sc Life Sciences & Biotech", ["Biochemistry", "Cell Biology", "Genetics", "Biostatistics", "Research Methodology", "Lab Instrumentation"]),
]

EXTRA_SCORING_PROFILES = [
    {
        "slug": "mechanical-engineer",
        "career_title": "Mechanical Engineer",
        "domain_name": "Mechanical Engineering",
        "required_skills": ["Engineering Mechanics", "Thermodynamics", "Manufacturing Technology", "Machine Design", "CAD", "Fluid Mechanics"],
        "preferred_skills": ["SolidWorks", "AutoCAD", "Robotics", "MATLAB"],
    },
    {
        "slug": "civil-engineer",
        "career_title": "Civil Engineer",
        "domain_name": "Civil Engineering",
        "required_skills": ["Structural Engineering", "Surveying", "Construction Technology", "Building Materials", "AutoCAD"],
        "preferred_skills": ["STAAD.Pro", "Revit", "Geotechnical Engineering", "Quantity Surveying"],
    },
    {
        "slug": "electrical-engineer",
        "career_title": "Electrical Engineer",
        "domain_name": "Electrical & Electronics Engineering",
        "required_skills": ["Circuit Theory", "Electrical Machines", "Power Systems", "Digital Electronics", "Embedded Systems"],
        "preferred_skills": ["MATLAB", "PCB Design", "Microcontrollers", "VLSI"],
    },
    {
        "slug": "business-analyst",
        "career_title": "Business Analyst",
        "domain_name": "Business & Commerce",
        "required_skills": ["Excel", "Business Analytics", "Financial Analysis", "SQL", "Business Communication"],
        "preferred_skills": ["Power BI", "Accounting", "Economics", "Management"],
    },
]


def seed_universal_scoring(db: Session) -> None:
    """Seed domains, degrees, departments, subjects, and configurable career scoring profiles."""
    domain_map = {}
    for name, desc, skills in UNIVERSAL_DOMAINS:
        dom = db.query(AcademicDomain).filter(AcademicDomain.name == name).first()
        if not dom:
            dom = AcademicDomain(name=name, description=desc, skills=skills)
            db.add(dom)
            db.flush()
        domain_map[name] = dom

    degree_map = {}
    for dname, lvl in DEGREES_SEED:
        deg = db.query(Degree).filter(Degree.name == dname).first()
        if not deg:
            deg = Degree(name=dname, education_level=lvl)
            db.add(deg)
            db.flush()
        degree_map[dname] = deg

    for dom_name, deg_name, dept_name, subjects in DEPARTMENTS_AND_SUBJECTS:
        dept = db.query(Department).filter(Department.name == dept_name).first()
        if not dept:
            dept = Department(
                domain_id=domain_map[dom_name].id,
                degree_id=degree_map[deg_name].id,
                name=dept_name,
            )
            db.add(dept)
            db.flush()
            for subj in subjects:
                db.add(
                    AcademicSubject(
                        department_id=dept.id,
                        domain_name=dom_name,
                        name=subj,
                        default_max_marks=100.0,
                        is_custom=False,
                    )
                )

    # Create individual scoring profiles for all 20 existing careers
    for career in db.query(Career).all():
        prof = db.query(ScoringProfile).filter(ScoringProfile.slug == career.slug).first()
        if not prof:
            req = list(career.required_skills or [])
            split_idx = max(4, min(len(req), round(len(req) * 0.7)))
            pref = list(dict.fromkeys((req[split_idx:] or []) + (career.tools_technologies or [])[:3]))
            pref = [s for s in pref if s not in req[:split_idx]]
            db.add(
                ScoringProfile(
                    career_id=career.id,
                    slug=career.slug,
                    career_title=career.title,
                    domain_name=career.category,
                    required_skills=req[:split_idx],
                    preferred_skills=pref[:5],
                    required_weight=0.80,
                    preferred_weight=0.20,
                    readiness_weights=DEFAULT_READINESS_WEIGHTS,
                )
            )

    # Add non-CS engineering & commerce scoring profiles
    for extra in EXTRA_SCORING_PROFILES:
        if not db.query(ScoringProfile).filter(ScoringProfile.slug == extra["slug"]).first():
            db.add(
                ScoringProfile(
                    career_id=None,
                    slug=extra["slug"],
                    career_title=extra["career_title"],
                    domain_name=extra["domain_name"],
                    required_skills=extra["required_skills"],
                    preferred_skills=extra["preferred_skills"],
                    required_weight=0.80,
                    preferred_weight=0.20,
                    readiness_weights=DEFAULT_READINESS_WEIGHTS,
                )
            )

    db.commit()
