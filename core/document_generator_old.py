"""
CareerLens AI - Document Generation Service
Generates DOCX and PDF resumes with genuinely different templates.

Templates:
- Classic ATS: Single-column, clean, maximum ATS readability
- Modern Professional: Two-tone header, clean hierarchy
- Executive Minimal: Premium minimal, strong experience emphasis
- Early Career: Education/skills/projects first
"""
from __future__ import annotations
import io
import os
from datetime import datetime
from typing import Optional

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import docx.opc.constants

from core.models import CandidateProfile, ResumeVersion


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def _pt(pt_value: float):
    return Pt(pt_value)


def _rgb(r, g, b):
    return RGBColor(r, g, b)


def _add_hr(doc: Document, color=(200, 200, 200)):
    """Add a horizontal rule paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '{:02X}{:02X}{:02X}'.format(*color))
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def _set_cell_bg(cell, r, g, b):
    """Set cell background color."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), '{:02X}{:02X}{:02X}'.format(r, g, b))
    tcPr.append(shd)


def _build_candidate_data(candidate: CandidateProfile, resume_version: ResumeVersion) -> dict:
    """Merge candidate profile and optimized resume version into a render dict."""
    name = resume_version.candidate_name or candidate.name or "Candidate Name"
    contact_parts = []
    if candidate.email:
        contact_parts.append(candidate.email)
    if candidate.phone:
        contact_parts.append(candidate.phone)
    if candidate.location:
        contact_parts.append(candidate.location)
    if candidate.linkedin:
        contact_parts.append(candidate.linkedin)
    contact = "  |  ".join(contact_parts)

    summary = resume_version.summary or candidate.summary or ""

    # Experience: use optimized bullets if available, else raw
    experience = []
    for exp in candidate.experience:
        company = exp.company
        title = exp.title
        date_range = f"{exp.start} – {exp.end}" if exp.start else ""
        internship_label = " (Internship)" if exp.is_internship else ""
        # Use optimized bullets if available for this company
        bullets = resume_version.experience_bullets.get(company, exp.bullets)
        experience.append({
            "title": title + internship_label,
            "company": company,
            "date": date_range,
            "bullets": bullets[:6],
        })

    # Skills: use prioritized list from optimization
    skills = resume_version.prioritized_skills or candidate.all_skills

    # Projects: use prioritized subset
    prioritized_proj_names = set(resume_version.prioritized_projects)
    projects = []
    for p in candidate.projects:
        if not prioritized_proj_names or p.name in prioritized_proj_names:
            projects.append({
                "name": p.name,
                "description": p.description,
                "tech": ", ".join(p.technologies) if p.technologies else "",
                "outcome": p.metric or p.outcome,
            })

    education = []
    for e in candidate.education:
        education.append({
            "degree": e.degree + (" in " + e.field if e.field else ""),
            "institution": e.institution,
            "year": e.year,
            "gpa": e.gpa,
        })

    certifications = [
        f"{c.name}" + (f" ({c.year})" if c.year else "")
        for c in candidate.certifications
    ]

    return {
        "name": name,
        "contact": contact,
        "summary": summary,
        "experience": experience,
        "skills": skills,
        "projects": projects,
        "education": education,
        "certifications": certifications,
        "target_role": resume_version.target_role,
    }


# ─────────────────────────────────────────────
# TEMPLATE 1: Classic ATS
# Single-column, maximum ATS readability
# ─────────────────────────────────────────────
def _generate_classic_ats(doc: Document, data: dict):
    # Page margins (narrow-ish for single column)
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # --- NAME ---
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    name_run = name_p.add_run(data["name"].upper())
    name_run.font.size = Pt(18)
    name_run.font.bold = True
    name_run.font.color.rgb = _rgb(15, 23, 42)
    name_p.paragraph_format.space_before = Pt(0)
    name_p.paragraph_format.space_after = Pt(2)

    # --- CONTACT ---
    contact_p = doc.add_paragraph(data["contact"])
    contact_p.runs[0].font.size = Pt(9)
    contact_p.runs[0].font.color.rgb = _rgb(100, 116, 139)
    contact_p.paragraph_format.space_after = Pt(4)

    _add_hr(doc, (79, 70, 229))

    def add_section_header(title: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(title.upper())
        run.font.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = _rgb(79, 70, 229)
        _add_hr(doc, (200, 200, 200))

    def add_bullet(text: str):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(text)
        run.font.size = Pt(9.5)

    # --- SUMMARY ---
    if data["summary"]:
        add_section_header("Professional Summary")
        s = doc.add_paragraph(data["summary"])
        s.runs[0].font.size = Pt(9.5)
        s.paragraph_format.space_after = Pt(4)

    # --- EXPERIENCE ---
    if data["experience"]:
        add_section_header("Work Experience")
        for job in data["experience"]:
            jp = doc.add_paragraph()
            jp.paragraph_format.space_before = Pt(5)
            jp.paragraph_format.space_after = Pt(1)
            title_run = jp.add_run(job["title"])
            title_run.bold = True
            title_run.font.size = Pt(10)
            title_run.font.color.rgb = _rgb(15, 23, 42)
            jp.add_run(f"  —  {job['company']}")
            if job["date"]:
                jp.add_run(f"  |  {job['date']}").font.color.rgb = _rgb(100, 116, 139)
            for bullet in job["bullets"]:
                add_bullet(bullet)

    # --- EDUCATION ---
    if data["education"]:
        add_section_header("Education")
        for edu in data["education"]:
            ep = doc.add_paragraph()
            ep.paragraph_format.space_before = Pt(3)
            er = ep.add_run(edu["degree"])
            er.bold = True
            er.font.size = Pt(10)
            ep.add_run(f"  —  {edu['institution']}")
            if edu["year"]:
                ep.add_run(f"  |  {edu['year']}")
            if edu["gpa"]:
                ep.add_run(f"  |  GPA: {edu['gpa']}")

    # --- SKILLS ---
    if data["skills"]:
        add_section_header("Technical Skills")
        skills_text = "  •  ".join(data["skills"][:20])
        sp = doc.add_paragraph(skills_text)
        sp.runs[0].font.size = Pt(9.5)

    # --- PROJECTS ---
    if data["projects"]:
        add_section_header("Projects")
        for proj in data["projects"]:
            pp = doc.add_paragraph()
            pp.paragraph_format.space_before = Pt(4)
            pr = pp.add_run(proj["name"])
            pr.bold = True
            pr.font.size = Pt(10)
            if proj["tech"]:
                pp.add_run(f"  |  {proj['tech']}").font.size = Pt(9)
            if proj["description"]:
                add_bullet(proj["description"])
            if proj["outcome"]:
                add_bullet(f"Outcome: {proj['outcome']}")

    # --- CERTIFICATIONS ---
    if data["certifications"]:
        add_section_header("Certifications")
        for cert in data["certifications"]:
            add_bullet(cert)


# ─────────────────────────────────────────────
# TEMPLATE 2: Modern Professional
# Two-tone header, sidebar for skills
# ─────────────────────────────────────────────
def _generate_modern_professional(doc: Document, data: dict):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(0)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(0)
        section.right_margin = Cm(0)

    # --- HEADER TABLE (full-width purple banner) ---
    header_table = doc.add_table(rows=1, cols=1)
    header_table.style = 'Table Grid'
    hcell = header_table.cell(0, 0)
    _set_cell_bg(hcell, 79, 70, 229)  # indigo
    # Remove table borders
    tbl = header_table._tbl
    tblPr = tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{border_name}')
        b.set(qn('w:val'), 'none')
        tblBorders.append(b)
    tblPr.append(tblBorders)

    # Content in header cell
    hcell.paragraphs[0].clear()
    hp = hcell.paragraphs[0]
    hp.paragraph_format.space_before = Pt(16)
    hp.paragraph_format.left_indent = Cm(1.5)
    hp.paragraph_format.right_indent = Cm(1.5)
    nr = hp.add_run(data["name"].upper())
    nr.font.bold = True
    nr.font.size = Pt(20)
    nr.font.color.rgb = _rgb(255, 255, 255)

    hp2 = hcell.add_paragraph()
    hp2.paragraph_format.space_before = Pt(2)
    hp2.paragraph_format.space_after = Pt(14)
    hp2.paragraph_format.left_indent = Cm(1.5)
    cr = hp2.add_run(data["contact"])
    cr.font.size = Pt(9)
    cr.font.color.rgb = _rgb(199, 210, 254)  # indigo-200

    if data["target_role"]:
        hp3 = hcell.add_paragraph()
        hp3.paragraph_format.space_before = Pt(0)
        hp3.paragraph_format.space_after = Pt(10)
        hp3.paragraph_format.left_indent = Cm(1.5)
        rr = hp3.add_run(f"Target: {data['target_role']}")
        rr.font.size = Pt(9)
        rr.font.italic = True
        rr.font.color.rgb = _rgb(165, 180, 252)

    # --- CONTENT (left margin applied) ---
    def add_section_header(title: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Cm(1.5)
        run = p.add_run(title.upper())
        run.font.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = _rgb(79, 70, 229)
        # Underline with letter spacing
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(3)
        p2.paragraph_format.left_indent = Cm(1.5)
        r2 = p2.add_run("─" * 40)
        r2.font.size = Pt(6)
        r2.font.color.rgb = _rgb(199, 210, 254)

    def add_bullet(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.9)
        p.paragraph_format.first_line_indent = Cm(-0.3)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run("▸  ")
        r.font.size = Pt(8)
        r.font.color.rgb = _rgb(79, 70, 229)
        r2 = p.add_run(text)
        r2.font.size = Pt(9.5)

    if data["summary"]:
        add_section_header("Summary")
        sp = doc.add_paragraph()
        sp.paragraph_format.left_indent = Cm(1.5)
        sp.paragraph_format.right_indent = Cm(1.5)
        sp.paragraph_format.space_after = Pt(4)
        sr = sp.add_run(data["summary"])
        sr.font.size = Pt(9.5)
        sr.font.italic = True

    if data["experience"]:
        add_section_header("Experience")
        for job in data["experience"]:
            jp = doc.add_paragraph()
            jp.paragraph_format.left_indent = Cm(1.5)
            jp.paragraph_format.space_before = Pt(6)
            jp.paragraph_format.space_after = Pt(1)
            tr = jp.add_run(job["title"])
            tr.bold = True
            tr.font.size = Pt(10.5)
            tr.font.color.rgb = _rgb(15, 23, 42)
            cr = jp.add_run(f"  ·  {job['company']}")
            cr.font.size = Pt(9.5)
            cr.font.color.rgb = _rgb(79, 70, 229)
            if job["date"]:
                dr = jp.add_run(f"  ·  {job['date']}")
                dr.font.size = Pt(8.5)
                dr.font.color.rgb = _rgb(100, 116, 139)
                dr.italic = True
            for bullet in job["bullets"]:
                add_bullet(bullet)

    if data["education"]:
        add_section_header("Education")
        for edu in data["education"]:
            ep = doc.add_paragraph()
            ep.paragraph_format.left_indent = Cm(1.5)
            ep.paragraph_format.space_before = Pt(4)
            er = ep.add_run(edu["degree"])
            er.bold = True
            er.font.size = Pt(10)
            ep.add_run(f"  ·  {edu['institution']}")
            if edu["year"]:
                ep.add_run(f"  ·  {edu['year']}")

    if data["skills"]:
        add_section_header("Skills")
        # Skill chips in a paragraph
        sp = doc.add_paragraph()
        sp.paragraph_format.left_indent = Cm(1.5)
        sp.paragraph_format.space_after = Pt(4)
        for i, skill in enumerate(data["skills"][:18]):
            r = sp.add_run(f"  {skill}  ")
            r.font.size = Pt(9)
            if i % 3 == 2:
                sp.add_run(" ")

    if data["projects"]:
        add_section_header("Projects")
        for proj in data["projects"]:
            pp = doc.add_paragraph()
            pp.paragraph_format.left_indent = Cm(1.5)
            pp.paragraph_format.space_before = Pt(4)
            pr = pp.add_run(proj["name"])
            pr.bold = True
            pr.font.size = Pt(10)
            pr.font.color.rgb = _rgb(79, 70, 229)
            if proj["tech"]:
                pp.add_run(f"  ·  {proj['tech']}")
            if proj["description"]:
                add_bullet(proj["description"])

    if data["certifications"]:
        add_section_header("Certifications")
        for cert in data["certifications"]:
            add_bullet(cert)


# ─────────────────────────────────────────────
# TEMPLATE 3: Executive Minimal
# Premium minimal, strong experience emphasis
# Dark serif feel, wide margins, premium spacing
# ─────────────────────────────────────────────
def _generate_executive_minimal(doc: Document, data: dict):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(3.5)

    # --- NAME (large, centered) ---
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_p.paragraph_format.space_before = Pt(0)
    name_p.paragraph_format.space_after = Pt(4)
    nr = name_p.add_run(data["name"])
    nr.font.size = Pt(22)
    nr.font.bold = True
    nr.font.color.rgb = _rgb(15, 23, 42)

    # --- CONTACT (centered, subdued) ---
    cp = doc.add_paragraph(data["contact"])
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(2)
    if cp.runs:
        cp.runs[0].font.size = Pt(9)
        cp.runs[0].font.color.rgb = _rgb(100, 116, 139)

    # Centered divider
    dp = doc.add_paragraph("— — —")
    dp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if dp.runs:
        dp.runs[0].font.color.rgb = _rgb(79, 70, 229)
    dp.paragraph_format.space_after = Pt(10)

    def add_section_header(title: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(title)
        run.font.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = _rgb(15, 23, 42)
        # underline the section
        run2 = p.add_run()
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(4)
        r2 = p2.add_run("_" * 60)
        r2.font.size = Pt(1)
        r2.font.color.rgb = _rgb(79, 70, 229)

    def add_bullet(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.15)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r1 = p.add_run("·  ")
        r1.font.color.rgb = _rgb(79, 70, 229)
        r1.font.size = Pt(10)
        r2 = p.add_run(text)
        r2.font.size = Pt(9.5)

    # EXPERIENCE FIRST (Executive = experience-led)
    if data["experience"]:
        add_section_header("PROFESSIONAL EXPERIENCE")
        for job in data["experience"]:
            jp = doc.add_paragraph()
            jp.paragraph_format.space_before = Pt(8)
            jp.paragraph_format.space_after = Pt(1)
            tr = jp.add_run(job["title"])
            tr.bold = True
            tr.font.size = Pt(11)
            jp.add_run(f"  —  {job['company']}")
            if job["date"]:
                jp.add_run(f"  ({job['date']})")
            for bullet in job["bullets"]:
                add_bullet(bullet)

    if data["summary"]:
        add_section_header("EXECUTIVE PROFILE")
        sp = doc.add_paragraph(data["summary"])
        if sp.runs:
            sp.runs[0].font.size = Pt(10)
            sp.runs[0].font.italic = True

    if data["education"]:
        add_section_header("EDUCATION")
        for edu in data["education"]:
            ep = doc.add_paragraph()
            ep.paragraph_format.space_before = Pt(4)
            er = ep.add_run(edu["degree"])
            er.bold = True
            er.font.size = Pt(10.5)
            ep.add_run(f"  —  {edu['institution']}")
            if edu["year"]:
                ep.add_run(f"  ({edu['year']})")

    if data["skills"]:
        add_section_header("CORE COMPETENCIES")
        # Skills in a clean comma-separated single paragraph
        skills_p = doc.add_paragraph("   ·   ".join(data["skills"][:16]))
        if skills_p.runs:
            skills_p.runs[0].font.size = Pt(9.5)

    if data["projects"]:
        add_section_header("SELECT PROJECTS")
        for proj in data["projects"]:
            pp = doc.add_paragraph()
            pp.paragraph_format.space_before = Pt(5)
            pr = pp.add_run(proj["name"])
            pr.bold = True
            pr.font.size = Pt(10.5)
            if proj["description"]:
                add_bullet(proj["description"])

    if data["certifications"]:
        add_section_header("CERTIFICATIONS")
        certs_p = doc.add_paragraph("  ·  ".join(data["certifications"]))
        if certs_p.runs:
            certs_p.runs[0].font.size = Pt(9.5)


# ─────────────────────────────────────────────
# TEMPLATE 4: Early Career
# Education/Projects/Skills first
# Bright, inviting, student-friendly
# ─────────────────────────────────────────────
def _generate_early_career(doc: Document, data: dict):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)

    # --- HEADER with colored accent bar ---
    # Name
    name_p = doc.add_paragraph()
    name_p.paragraph_format.space_before = Pt(0)
    name_p.paragraph_format.space_after = Pt(1)
    nr = name_p.add_run(data["name"])
    nr.font.size = Pt(20)
    nr.font.bold = True
    nr.font.color.rgb = _rgb(79, 70, 229)

    # Role tag
    rp = doc.add_paragraph()
    rr = rp.add_run(data.get("target_role", "Early Career Professional"))
    rr.font.size = Pt(10)
    rr.font.italic = True
    rr.font.color.rgb = _rgb(124, 58, 237)
    rp.paragraph_format.space_after = Pt(2)

    # Contact
    cp = doc.add_paragraph(data["contact"])
    if cp.runs:
        cp.runs[0].font.size = Pt(9)
        cp.runs[0].font.color.rgb = _rgb(100, 116, 139)
    cp.paragraph_format.space_after = Pt(6)

    _add_hr(doc, (124, 58, 237))

    def add_section_header(title: str, color=(79, 70, 229)):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(f"◆ {title}")
        run.font.bold = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = _rgb(*color)

    def add_bullet(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run("→  ")
        r.font.size = Pt(8.5)
        r.font.color.rgb = _rgb(124, 58, 237)
        r2 = p.add_run(text)
        r2.font.size = Pt(9.5)

    # EDUCATION FIRST
    if data["education"]:
        add_section_header("Education")
        for edu in data["education"]:
            ep = doc.add_paragraph()
            ep.paragraph_format.space_before = Pt(4)
            er = ep.add_run(edu["degree"])
            er.bold = True
            er.font.size = Pt(10.5)
            ep.add_run(f"  —  {edu['institution']}")
            if edu["year"]:
                ep.add_run(f"  |  {edu['year']}")
            if edu["gpa"]:
                gpr = ep.add_run(f"  |  GPA: {edu['gpa']}")
                gpr.font.color.rgb = _rgb(79, 70, 229)

    # SKILLS SECOND
    if data["skills"]:
        add_section_header("Skills & Technologies")
        sp = doc.add_paragraph()
        for skill in data["skills"][:20]:
            r = sp.add_run(f"  [{skill}]  ")
            r.font.size = Pt(9)
            r.font.color.rgb = _rgb(79, 70, 229)

    # PROJECTS THIRD (key for early career)
    if data["projects"]:
        add_section_header("Projects")
        for proj in data["projects"]:
            pp = doc.add_paragraph()
            pp.paragraph_format.space_before = Pt(5)
            pr = pp.add_run(proj["name"])
            pr.bold = True
            pr.font.size = Pt(10.5)
            pr.font.color.rgb = _rgb(15, 23, 42)
            if proj["tech"]:
                pp.add_run(f"  |  Tech: {proj['tech']}").font.size = Pt(9)
            if proj["description"]:
                add_bullet(proj["description"])
            if proj["outcome"]:
                add_bullet(f"Result: {proj['outcome']}")

    # SUMMARY
    if data["summary"]:
        add_section_header("About Me")
        sp = doc.add_paragraph(data["summary"])
        if sp.runs:
            sp.runs[0].font.size = Pt(9.5)
            sp.runs[0].font.italic = True

    # EXPERIENCE
    if data["experience"]:
        add_section_header("Experience")
        for job in data["experience"]:
            jp = doc.add_paragraph()
            jp.paragraph_format.space_before = Pt(5)
            tr = jp.add_run(job["title"])
            tr.bold = True
            tr.font.size = Pt(10.5)
            jp.add_run(f"  —  {job['company']}")
            if job["date"]:
                jp.add_run(f"  |  {job['date']}")
            for bullet in job["bullets"]:
                add_bullet(bullet)

    # CERTIFICATIONS
    if data["certifications"]:
        add_section_header("Certifications & Courses")
        for cert in data["certifications"]:
            add_bullet(cert)


# ─────────────────────────────────────────────
# PUBLIC API
# ─────────────────────────────────────────────
_TEMPLATE_RENDERERS = {
    "Classic ATS": _generate_classic_ats,
    "Modern Professional": _generate_modern_professional,
    "Executive Minimal": _generate_executive_minimal,
    "Early Career": _generate_early_career,
}


def generate_docx(
    candidate: CandidateProfile,
    resume_version: ResumeVersion,
) -> bytes:
    """
    Generate a DOCX file from a CandidateProfile and ResumeVersion.
    Returns raw bytes suitable for download.
    """
    doc = Document()

    # Remove default styles that might interfere
    for style in doc.styles:
        if style.type == WD_STYLE_TYPE.PARAGRAPH:
            if style.name in ("Normal", "List Bullet"):
                style.font.name = "Calibri"
                style.font.size = Pt(10)

    data = _build_candidate_data(candidate, resume_version)

    template = resume_version.template
    renderer = _TEMPLATE_RENDERERS.get(template, _generate_classic_ats)
    renderer(doc, data)

    # Save to bytes
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


def generate_pdf_from_docx(docx_bytes: bytes) -> bytes:
    """
    Generate a simple PDF resume using ReportLab.
    This is a simplified text-based PDF when docx2pdf is not available.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, inch
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, HRFlowable, ListFlowable, ListItem
    )
    from reportlab.lib.enums import TA_LEFT, TA_CENTER

    # Parse docx bytes to extract text (simplified)
    doc_in = Document(io.BytesIO(docx_bytes))

    buf = io.BytesIO()
    pdf = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=2*cm,
        bottomMargin=2*cm,
        leftMargin=2.5*cm,
        rightMargin=2.5*cm,
    )

    styles = getSampleStyleSheet()
    INDIGO = colors.HexColor('#4f46e5')
    DARK = colors.HexColor('#0f172a')
    MUTED = colors.HexColor('#64748b')

    name_style = ParagraphStyle(
        'name', fontSize=18, fontName='Helvetica-Bold', textColor=DARK,
        spaceAfter=4, spaceBefore=0,
    )
    contact_style = ParagraphStyle(
        'contact', fontSize=9, fontName='Helvetica', textColor=MUTED,
        spaceAfter=8,
    )
    section_style = ParagraphStyle(
        'section', fontSize=10, fontName='Helvetica-Bold', textColor=INDIGO,
        spaceBefore=12, spaceAfter=4, leftIndent=0,
    )
    body_style = ParagraphStyle(
        'body', fontSize=9.5, fontName='Helvetica',
        spaceBefore=2, spaceAfter=2, leftIndent=0,
    )
    bullet_style = ParagraphStyle(
        'bullet', fontSize=9.5, fontName='Helvetica',
        spaceBefore=1, spaceAfter=1, leftIndent=12, bulletIndent=4,
    )
    bold_style = ParagraphStyle(
        'bold', fontSize=10, fontName='Helvetica-Bold', textColor=DARK,
        spaceBefore=6, spaceAfter=1,
    )

    story = []
    current_section = ""
    is_bullet = False

    for para in doc_in.paragraphs:
        text = para.text.strip()
        if not text:
            story.append(Spacer(1, 4))
            continue

        # Simple heuristic: check bold/size from first run
        is_bold = any(r.bold for r in para.runs if r.text.strip())
        font_size = None
        for r in para.runs:
            if r.font.size:
                font_size = r.font.size.pt
                break

        # Name (large bold at top)
        if font_size and font_size >= 16 and is_bold:
            story.append(Paragraph(text, name_style))
        elif font_size and font_size <= 9.5 and not is_bold and len(text) > 30:
            story.append(Paragraph(text, contact_style))
        elif is_bold and font_size and font_size >= 10 and len(text) < 40:
            # Could be section header or job title
            if text.upper() == text or any(
                sec in text.lower()
                for sec in ["experience", "education", "skills", "summary", "project", "cert"]
            ):
                story.append(HRFlowable(width="100%", thickness=0.5, color=INDIGO))
                story.append(Paragraph(text.upper(), section_style))
            else:
                story.append(Paragraph(text, bold_style))
        else:
            if any(text.startswith(c) for c in ["•", "·", "→", "▸", "◦", "-"]):
                clean = text.lstrip("•·→▸◦- ").strip()
                story.append(Paragraph(f"• {clean}", bullet_style))
            else:
                story.append(Paragraph(text, body_style))

    pdf.build(story)
    buf.seek(0)
    return buf.read()
