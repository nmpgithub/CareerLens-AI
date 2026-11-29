"""
CareerLens AI - NLP Resume Parser
Deterministic + heuristic resume parsing into structured CandidateProfile.
Designed to work WITHOUT an LLM, using regex + pattern matching.
LLM enrichment is added on top when available.
"""
from __future__ import annotations
import re
from core.models import (
    CandidateProfile,
    EducationEntry,
    ExperienceEntry,
    ProjectEntry,
    CertificationEntry,
    SkillExtraction,
    AchievementExtraction,
)

# ─────────────────────────────────────────────
# SECTION HEADERS (regex patterns)
# ─────────────────────────────────────────────
_SECTION_PATTERNS = {
    "summary": r"(professional\s+summary|summary|objective|profile|about\s+me)",
    "experience": r"(work\s+experience|professional\s+experience|experience|employment|career\s+history)",
    "education": r"(education|academic|qualifications?|degrees?)",
    "projects": r"(projects?|academic\s+projects?|personal\s+projects?|portfolio)",
    "certifications": r"(certifications?|courses?|credentials?|licenses?|achievements?)",
    "skills": r"(technical\s+skills?|skills?|core\s+competencies?|competencies?|expertise)",
    "leadership": r"(leadership|extra[-\s]?curricular|activities|volunteer|involvement)",
}

# ─────────────────────────────────────────────
# SKILL TAXONOMY - normalized lists
# (supplemented by market data at runtime)
# ─────────────────────────────────────────────
TECHNICAL_SKILLS = [
    "python", "sql", "r", "java", "javascript", "typescript", "c++", "c#",
    "excel", "vba", "dax", "m-query", "matlab", "scala", "rust",
    "mysql", "postgresql", "sqlite", "sql server", "oracle", "mongodb",
    "snowflake", "redshift", "bigquery", "databricks",
    "power bi", "tableau", "looker", "qlik", "spotfire", "metabase",
    "aws", "azure", "gcp", "google cloud", "cloud computing",
    "machine learning", "deep learning", "nlp", "computer vision",
    "scikit-learn", "tensorflow", "pytorch", "keras",
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "spark", "hadoop", "kafka", "airflow", "dbt", "etl",
    "git", "github", "gitlab", "docker", "kubernetes", "ci/cd",
    "api", "rest api", "fastapi", "flask", "django",
    "html", "css", "react", "angular", "vue",
    "jira", "confluence", "trello", "asana", "monday.com",
    "microsoft office", "microsoft visio", "microsoft project",
    "google analytics", "google sheets",
]

BUSINESS_SKILLS = [
    "business analysis", "requirements gathering", "requirements documentation",
    "use case development", "stakeholder management", "process optimization",
    "process mapping", "process improvement", "gap analysis", "business process analysis",
    "functional specifications", "requirements analysis", "change management",
    "project management", "product management", "agile", "scrum", "waterfall",
    "sdlc", "uat", "user acceptance testing", "brd", "frd",
    "data analysis", "reporting", "dashboard development", "kpi analysis",
    "business intelligence", "market research", "competitive analysis",
    "financial analysis", "risk management", "supply chain",
    "crm", "salesforce", "erp", "sap",
]

SOFT_SKILLS = [
    "communication", "presentation", "leadership", "teamwork", "collaboration",
    "problem solving", "critical thinking", "analytical thinking", "decision making",
    "time management", "adaptability", "creativity", "attention to detail",
    "multitasking", "conflict resolution", "negotiation", "mentoring",
]

ALL_KNOWN_SKILLS = list(set(TECHNICAL_SKILLS + BUSINESS_SKILLS + SOFT_SKILLS))


def _extract_contact(text: str) -> dict:
    """Extract name, email, phone, linkedin from resume header."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    result = {
        "name": "",
        "email": "",
        "phone": "",
        "linkedin": "",
        "github": "",
        "location": "",
    }

    # Email
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", text, re.I)
    if email_match:
        result["email"] = email_match.group()

    # Phone (various formats)
    phone_match = re.search(
        r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text
    )
    if phone_match:
        result["phone"] = phone_match.group().strip()

    # LinkedIn
    linkedin_match = re.search(
        r"linkedin\.com/in/[\w-]+", text, re.I
    )
    if linkedin_match:
        result["linkedin"] = "https://" + linkedin_match.group()

    # GitHub
    github_match = re.search(r"github\.com/[\w-]+", text, re.I)
    if github_match:
        result["github"] = "https://" + github_match.group()

    # Name: typically the first non-empty line before any email
    for line in lines[:6]:
        if "@" not in line and not re.search(r"\d{3}", line):
            if len(line.split()) in [1, 2, 3, 4]:
                if re.match(r"^[A-Za-z\s\-\.]+$", line):
                    result["name"] = line
                    break

       # Location — conservative extraction only
    header_text = "\n".join(lines[:8])

    location_patterns = [
        r"\b([A-Za-z][A-Za-z .'-]{2,30}),\s*(Uttar Pradesh|Delhi|Haryana|Uttarakhand|Maharashtra|Karnataka|Rajasthan|Punjab|Gujarat|India)\b",
        r"\b(Delhi NCR|New Delhi|Delhi|Dehradun|Gurgaon|Gurugram|Noida|Bareilly|Bengaluru|Bangalore|Mumbai|Pune|Hyderabad|Chennai|Kolkata)\b",
    ]

    for pattern in location_patterns:
        loc_match = re.search(pattern, header_text, re.I)

        if loc_match:
            location = loc_match.group(0).strip()

            if len(location) >= 4 and not re.fullmatch(
                r"[A-Za-z]{1,3},\s*[A-Z]{2}", location
            ):
                result["location"] = location
                break

    return result


def _split_sections(text: str) -> dict[str, str]:
    """Split resume text into named sections using header detection."""
    lines = text.split("\n")
    sections: dict[str, list[str]] = {"header": []}
    current_section = "header"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            sections.setdefault(current_section, []).append("")
            continue

        matched = False
        for sec_name, pattern in _SECTION_PATTERNS.items():
            if re.match(rf"^{pattern}\s*:?\s*$", stripped, re.I):
                current_section = sec_name
                sections.setdefault(current_section, [])
                matched = True
                break

        if not matched:
            sections.setdefault(current_section, []).append(stripped)

    return {k: "\n".join(v) for k, v in sections.items()}


def _extract_skills_from_section(text: str, skill_list: list[str]) -> list[str]:
    """Find, normalize and case-insensitively deduplicate skills."""
    text_lower = text.lower()
    found = []
    seen = set()

    preferred_names = {
        "sql": "SQL",
        "python": "Python",
        "excel": "Excel",
        "power bi": "Power BI",
        "tableau": "Tableau",
        "jira": "Jira",
        "uat": "UAT",
        "aws": "AWS",
        "gcp": "GCP",
        "azure": "Azure",
        "nlp": "NLP",
        "api": "API",
        "rest api": "REST API",
        "fastapi": "FastAPI",
        "github": "GitHub",
        "git": "Git",
        "numpy": "NumPy",
        "pandas": "Pandas",
        "business analysis": "Business Analysis",
        "requirements gathering": "Requirements Gathering",
        "project management": "Project Management",
        "stakeholder management": "Stakeholder Management",
        "data analysis": "Data Analysis",
        "data validation": "Data Validation",
        "communication": "Communication",
        "collaboration": "Collaboration",
        "leadership": "Leadership",
        "reporting": "Reporting",
        "cloud computing": "Cloud Computing",
    }

    for skill in skill_list:
        normalized = skill.strip().lower()

        if not normalized or normalized in seen:
            continue

        pattern = r"(?<!\w)" + re.escape(normalized) + r"(?!\w)"

        if re.search(pattern, text_lower):
            seen.add(normalized)
            display_name = preferred_names.get(normalized, skill.strip())
            found.append(display_name)

    return found


def _categorize_skills(skills: list[str]) -> dict[str, list[str]]:
    """Categorize found skills."""
    tech, biz, soft, tools = [], [], [], []
    for skill in skills:
        s = skill.lower()
        if s in [x.lower() for x in SOFT_SKILLS]:
            soft.append(skill)
        elif s in [x.lower() for x in BUSINESS_SKILLS]:
            biz.append(skill)
        elif s in [x.lower() for x in TECHNICAL_SKILLS]:
            tech.append(skill)
        else:
            tech.append(skill)  # default to technical
    return {"technical": tech, "business": biz, "soft": soft, "tools": tools}


def _extract_education(text: str) -> list[EducationEntry]:
    """Parse education entries from education section text."""
    entries = []
    degree_patterns = [
        r"(B\.?Tech|M\.?Tech|B\.?E|B\.?S|M\.?S|MBA|BBA|B\.?Com|M\.?Com|Ph\.?D|Bachelor[s]?|Master[s]?|Diploma)\s+(?:of|in|-)?\s*([\w\s,&]+?)(?:\n|,|from|\|)",
    ]
    year_pattern = r"\b(20\d{2})\b"
    gpa_pattern = r"(?:GPA|CGPA|CPI)\s*[:\-]?\s*([\d.]+)"

    # Simple heuristic: each paragraph with a degree keyword is an entry
    for block in re.split(r"\n\n+", text):
        if not block.strip():
            continue
        degree_match = None
        for pat in degree_patterns:
            m = re.search(pat, block, re.I)
            if m:
                degree_match = m
                break
        if degree_match or any(
            kw in block.lower()
            for kw in ["university", "college", "institute", "school", "academy"]
        ):
            entry = EducationEntry()
            if degree_match:
                entry.degree = degree_match.group(1).strip()
                entry.field = degree_match.group(2).strip() if degree_match.lastindex >= 2 else ""
            years = re.findall(year_pattern, block)
            if years:
                entry.year = years[-1]
            gpa_m = re.search(gpa_pattern, block, re.I)
            if gpa_m:
                entry.gpa = gpa_m.group(1)
            # Institution: line containing "university/college/institute"
            for line in block.split("\n"):
                if re.search(r"university|college|institute|school|academy", line, re.I):
                    entry.institution = line.strip()
                    break
            entries.append(entry)

    return entries


def _extract_experience(text: str) -> list[ExperienceEntry]:
    """Parse work experience from experience section."""
    entries = []
    # Split on common separators between job entries
    blocks = re.split(r"\n(?=[A-Z][^a-z\n]{2,}(?:\n|$))", text)

    date_pattern = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4})\s*[-–]\s*(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4}|Present|Current)"

    for block in blocks:
        if not block.strip():
            continue
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if len(lines) < 2:
            continue

        entry = ExperienceEntry()

        # Detect internship
        if re.search(r"intern(ship)?", block, re.I):
            entry.is_internship = True

        # Dates
        date_match = re.search(date_pattern, block, re.I)
        if date_match:
            entry.start = date_match.group(1)
            entry.end = date_match.group(2)

        # Title / company from first 2 lines
        entry.title = lines[0] if lines else ""
        entry.company = lines[1] if len(lines) > 1 else ""

        # Bullets: lines starting with bullet markers
        bullets = []
        for line in lines[2:]:
            if re.match(r"^[•\-\*▪◦→]", line) or (line and line[0].isupper()):
                clean = re.sub(r"^[•\-\*▪◦→]\s*", "", line).strip()
                if len(clean) > 15:
                    bullets.append(clean)

        entry.bullets = bullets[:8]  # cap at 8 bullets per job
        if entry.title or entry.company:
            entries.append(entry)

    return entries


def _extract_projects(text: str) -> list[ProjectEntry]:
    """Parse project entries."""
    entries = []
    blocks = re.split(r"\n(?=[A-Z])", text)

    for block in blocks:
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        entry = ProjectEntry()
        entry.name = lines[0]
        entry.description = " ".join(lines[1:3]) if len(lines) > 1 else ""

        # Technologies in parens or after | or on a "Tech:" line
        tech_match = re.search(r"(?:tech(?:nologies)?|tools?|stack)\s*[:\|]\s*([^\n]+)", block, re.I)
        if tech_match:
            entry.technologies = [t.strip() for t in re.split(r"[,|]", tech_match.group(1))]

        # Metric / outcome
        metric_match = re.search(r"\d+%|\d+x|\$[\d,]+", block)
        if metric_match:
            entry.metric = metric_match.group()

        entries.append(entry)

    return entries


def _extract_certifications(text: str) -> list[CertificationEntry]:
    """Parse certifications."""
    entries = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Year extraction
        year_m = re.search(r"\b(20\d{2})\b", line)
        cert = CertificationEntry(
            name=re.sub(r"\b20\d{2}\b", "", line).strip(" -|"),
            year=year_m.group(1) if year_m else "",
        )
        if cert.name:
            entries.append(cert)
    return entries


def _extract_achievements(text: str) -> list[AchievementExtraction]:
    """Find quantified achievements with metrics."""
    achievements = []
    metric_pattern = r"(\d+[\.,]?\d*\s*[%x]|\$[\d,]+|[\d,]+ (?:users?|clients?|records?|reports?))"
    for line in text.split("\n"):
        if re.search(metric_pattern, line, re.I):
            metric_m = re.search(metric_pattern, line, re.I)
            achievements.append(AchievementExtraction(
                description=line.strip(),
                metric=metric_m.group() if metric_m else "",
            ))
    return achievements


def parse_resume(
    resume_text: str,
    extra_skills: list[str] | None = None,
) -> CandidateProfile:
    """
    Main entry point: parse a raw resume text into a CandidateProfile.

    Strategy:
    1. Split into sections
    2. Extract contact info
    3. Extract skills using taxonomy + market skills
    4. Extract education, experience, projects, certifications
    5. Extract achievements with metrics
    """
    if not resume_text or not resume_text.strip():
        return CandidateProfile()

    # Merge taxonomy with extra market skills
    all_skills = list(set(ALL_KNOWN_SKILLS + (extra_skills or [])))

    # Split sections
    sections = _split_sections(resume_text)

    # Contact
    contact = _extract_contact(resume_text)

    # Skills — scan full text + skills section
    skills_text = sections.get("skills", "") + " " + resume_text
    all_found_skills = _extract_skills_from_section(skills_text, all_skills)
    categorized = _categorize_skills(all_found_skills)

    # Education
    edu_entries = _extract_education(sections.get("education", ""))

    # Experience
    exp_entries = _extract_experience(sections.get("experience", ""))

    # Projects
    proj_entries = _extract_projects(sections.get("projects", ""))

    # Certifications
    cert_entries = _extract_certifications(sections.get("certifications", ""))

    # Achievements (from full text)
    achievements = _extract_achievements(resume_text)

        # Years of experience — calculate using month + year ranges
    month_map = {
        "jan": 1, "january": 1,
        "feb": 2, "february": 2,
        "mar": 3, "march": 3,
        "apr": 4, "april": 4,
        "may": 5,
        "jun": 6, "june": 6,
        "jul": 7, "july": 7,
        "aug": 8, "august": 8,
        "sep": 9, "sept": 9, "september": 9,
        "oct": 10, "october": 10,
        "nov": 11, "november": 11,
        "dec": 12, "december": 12,
    }

    def parse_month_year(value):
        if not value:
            return None

        value = str(value).strip().lower()

        if value in ("present", "current"):
            return (2026, 11)

        year_match = re.search(r"(20\d{2}|19\d{2})", value)
        if not year_match:
            return None

        year = int(year_match.group(1))
        month = 1

        for month_name, month_number in month_map.items():
            if month_name in value:
                month = month_number
                break

        return year, month

    total_months = 0

    for exp in exp_entries:
        start = parse_month_year(exp.start)
        end = parse_month_year(exp.end)

        if start and end:
            months = ((end[0] - start[0]) * 12) + (end[1] - start[1]) + 1

            if 0 < months <= 600:
                total_months += months

    years_exp = round(total_months / 12, 1)

    # Student detection
    is_student = any(
        kw in resume_text.lower()
        for kw in ["pursuing", "currently studying", "undergraduate", "b.tech", "bba", "b.com", "semester"]
    )

    profile = CandidateProfile(
        name=contact["name"],
        email=contact["email"],
        phone=contact["phone"],
        location=contact["location"],
        linkedin=contact["linkedin"],
        github=contact["github"],
        summary=sections.get("summary", "").strip()[:500],
        education=edu_entries,
        experience=exp_entries,
        projects=proj_entries,
        certifications=cert_entries,
        technical_skills=categorized["technical"],
        business_skills=categorized["business"],
        soft_skills=categorized["soft"],
        tools=categorized["tools"],
        all_skills=all_found_skills,
        achievements=achievements,
        years_of_experience=years_exp,
        is_student=is_student,
        raw_text=resume_text,
        extraction_confidence=0.75,  # heuristic confidence
    )

    return profile
