"""
CareerLens AI - Professional Resume Document Generator

Four genuinely different resume formats:
1. Classic ATS
2. Modern Professional
3. Executive Minimal
4. Early Career
"""

from __future__ import annotations

import io
import re
from typing import Any

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from core.models import CandidateProfile, ResumeVersion


# ============================================================
# COLORS
# ============================================================

NAVY = (15, 23, 42)
SLATE = (71, 85, 105)
MUTED = (100, 116, 139)
INDIGO = (79, 70, 229)
INDIGO_LIGHT = (238, 242, 255)
PURPLE = (124, 58, 237)
GOLD = (180, 135, 45)
LIGHT_GRAY = (241, 245, 249)
MID_GRAY = (203, 213, 225)
WHITE = (255, 255, 255)
BLACK = (17, 24, 39)


# ============================================================
# COMMON HELPERS
# ============================================================

def _rgb(color):
    return RGBColor(*color)


def _clean_text(value: Any) -> str:
    if value is None:
        return ""

    text = str(value)
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()

    repairs = {
        "inefficienci es": "inefficiencies",
        "seve rity": "severity",
    }

    for bad, good in repairs.items():
        text = text.replace(bad, good)

    return text


def _strip_bullet(text: str) -> str:
    text = _clean_text(text)
    return re.sub(
        r"^[\s•▪◦→▸◆■\-–—]+",
        "",
        text
    ).strip()


def _dedupe(items):
    output = []
    seen = set()

    for item in items or []:
        item = _clean_text(item)
        key = item.lower()

        if item and key not in seen:
            seen.add(key)
            output.append(item)

    return output


def _set_cell_bg(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()

    shd = OxmlElement("w:shd")
    shd.set(
        qn("w:fill"),
        "{:02X}{:02X}{:02X}".format(*color)
    )

    tc_pr.append(shd)


def _set_cell_margins(
    cell,
    top=80,
    start=100,
    bottom=80,
    end=100
):
    tc_pr = cell._tc.get_or_add_tcPr()

    tc_mar = tc_pr.first_child_found_in(
        "w:tcMar"
    )

    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)

    for margin, value in (
        ("top", top),
        ("start", start),
        ("bottom", bottom),
        ("end", end),
    ):
        node = tc_mar.find(qn(f"w:{margin}"))

        if node is None:
            node = OxmlElement(
                f"w:{margin}"
            )
            tc_mar.append(node)

        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def _remove_table_borders(table):
    tbl_pr = table._tbl.tblPr

    borders = OxmlElement(
        "w:tblBorders"
    )

    for edge in (
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV",
    ):
        tag = OxmlElement(
            f"w:{edge}"
        )
        tag.set(
            qn("w:val"),
            "nil"
        )

        borders.append(tag)

    tbl_pr.append(borders)


def _paragraph_bottom_border(
    paragraph,
    color=MID_GRAY,
    size="6"
):
    p_pr = paragraph._p.get_or_add_pPr()

    p_bdr = OxmlElement(
        "w:pBdr"
    )

    bottom = OxmlElement(
        "w:bottom"
    )

    bottom.set(
        qn("w:val"),
        "single"
    )

    bottom.set(
        qn("w:sz"),
        size
    )

    bottom.set(
        qn("w:space"),
        "3"
    )

    bottom.set(
        qn("w:color"),
        "{:02X}{:02X}{:02X}".format(
            *color
        )
    )

    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def _keep_with_next(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()

    keep = OxmlElement(
        "w:keepNext"
    )

    p_pr.append(keep)


def _set_doc_defaults(
    doc,
    font="Aptos",
    size=9.5
):
    normal = doc.styles["Normal"]

    normal.font.name = font
    normal.font.size = Pt(size)
    normal.font.color.rgb = _rgb(
        NAVY
    )

    normal._element.rPr.rFonts.set(
        qn("w:eastAsia"),
        font
    )


def _set_page(
    doc,
    top=1.5,
    bottom=1.5,
    left=1.7,
    right=1.7
):
    for section in doc.sections:

        section.top_margin = Cm(top)
        section.bottom_margin = Cm(bottom)

        section.left_margin = Cm(left)
        section.right_margin = Cm(right)


def _add_bullet(
    doc,
    text,
    accent=INDIGO,
    size=9.1
):
    text = _strip_bullet(text)

    if not text:
        return

    p = doc.add_paragraph()

    p.paragraph_format.left_indent = Cm(
        0.40
    )

    p.paragraph_format.first_line_indent = Cm(
        -0.25
    )

    p.paragraph_format.space_before = Pt(
        0.5
    )

    p.paragraph_format.space_after = Pt(
        2
    )

    p.paragraph_format.line_spacing = 1.05

    bullet = p.add_run("• ")

    bullet.bold = True
    bullet.font.color.rgb = _rgb(
        accent
    )

    bullet.font.size = Pt(size)

    run = p.add_run(text)

    run.font.size = Pt(size)
    run.font.color.rgb = _rgb(
        NAVY
    )


def _add_job_header(
    doc,
    job,
    accent=INDIGO,
    executive=False
):
    table = doc.add_table(
        rows=1,
        cols=2
    )

    table.autofit = False

    table.columns[0].width = Cm(
        12.2
    )

    table.columns[1].width = Cm(
        4.8
    )

    _remove_table_borders(
        table
    )

    left = table.cell(
        0,
        0
    )

    right = table.cell(
        0,
        1
    )

    _set_cell_margins(
        left,
        20,
        0,
        20,
        30
    )

    _set_cell_margins(
        right,
        20,
        30,
        20,
        0
    )

    p = left.paragraphs[0]

    p.paragraph_format.space_after = Pt(
        0
    )

    title = p.add_run(
        _clean_text(
            job.get("title")
        )
    )

    title.bold = True

    title.font.size = Pt(
        10.5 if executive else 10
    )

    title.font.color.rgb = _rgb(
        NAVY
    )

    company = _clean_text(
        job.get("company")
    )

    if company:

        company_p = left.add_paragraph()

        company_p.paragraph_format.space_before = Pt(
            0
        )

        company_p.paragraph_format.space_after = Pt(
            1
        )

        company_run = company_p.add_run(
            company
        )

        company_run.bold = True

        company_run.font.size = Pt(
            8.8
        )

        company_run.font.color.rgb = _rgb(
            accent if not executive
            else SLATE
        )

    date_p = right.paragraphs[0]

    date_p.alignment = (
        WD_ALIGN_PARAGRAPH.RIGHT
    )

    date_run = date_p.add_run(
        _clean_text(
            job.get("date")
        )
    )

    date_run.font.size = Pt(
        8.5
    )

    date_run.font.color.rgb = _rgb(
        MUTED
    )


# ============================================================
# BUILD CLEAN DATA
# ============================================================

def _build_candidate_data(
    candidate: CandidateProfile,
    resume_version: ResumeVersion
) -> dict:

    contact_parts = _dedupe([
        candidate.email,
        candidate.phone,
        candidate.location,
        candidate.linkedin,
    ])

    experience = []

    for exp in candidate.experience:

        company = _clean_text(
            exp.company
        )

        title = _clean_text(
            exp.title
        )

        if (
            exp.is_internship
            and "intern" not in title.lower()
        ):
            title = (
                f"{title} (Internship)"
                if title
                else "Internship"
            )

        start = _clean_text(
            exp.start
        )

        end = _clean_text(
            exp.end
        )

        date = ""

        if start and end:
            date = f"{start} – {end}"

        elif start:
            date = start

        optimized = (
            resume_version
            .experience_bullets
            .get(exp.company)
        )

        bullets = (
            optimized
            if optimized
            else exp.bullets
        )

        clean_bullets = []

        for bullet in bullets or []:

            bullet = _strip_bullet(
                bullet
            )

            if bullet:
                clean_bullets.append(
                    bullet
                )

        experience.append({
            "title": title,
            "company": company,
            "date": date,
            "bullets": clean_bullets[:6],
        })

    education = []

    for edu in candidate.education:

        degree = _clean_text(
            edu.degree
        )

        field = _clean_text(
            edu.field
        )

        if (
            field
            and field.lower()
            not in degree.lower()
        ):
            degree = (
                f"{degree} in {field}"
                if degree
                else field
            )

        education.append({
            "degree": degree,
            "institution": _clean_text(
                edu.institution
            ),
            "year": _clean_text(
                edu.year
            ),
            "gpa": _clean_text(
                edu.gpa
            ),
        })

    projects = []

    allowed_projects = set(
        resume_version
        .prioritized_projects
        or []
    )

    for project in candidate.projects:

        if (
            allowed_projects
            and project.name
            not in allowed_projects
        ):
            continue

        projects.append({
            "name": _clean_text(
                project.name
            ),
            "description": _strip_bullet(
                project.description
            ),
            "tech": ", ".join(
                _dedupe(
                    project.technologies
                )
            ),
            "outcome": _clean_text(
                project.metric
                or project.outcome
            ),
        })

    certifications = []

    for cert in candidate.certifications:

        name = _strip_bullet(
            cert.name
        )

        if not name:
            continue

        if name.upper() in {
            "SKILLS",
            "INTERESTS",
            "SKILLS & INTERESTS",
        }:
            continue

        parts = [name]

        issuer = _clean_text(
            cert.issuer
        )

        if (
            issuer
            and issuer.lower()
            not in name.lower()
        ):
            parts.append(
                issuer
            )

        if cert.year:
            parts.append(
                _clean_text(
                    cert.year
                )
            )

        certifications.append(
            " — ".join(parts)
        )

    skills = _dedupe(
        resume_version.prioritized_skills
        or candidate.all_skills
    )[:20]

    return {
        "name": _clean_text(
            resume_version.candidate_name
            or candidate.name
            or "Candidate Name"
        ),

        "contact": "  |  ".join(
            contact_parts
        ),

        "target_role": _clean_text(
            resume_version.target_role
        ),

        "summary": _clean_text(
            resume_version.summary
            or candidate.summary
        ),

        "experience": experience,

        "education": education,

        "skills": skills,

        "projects": projects,

        "certifications": _dedupe(
            certifications
        ),
    }


# ============================================================
# TEMPLATE 1 — CLASSIC ATS
# ============================================================

def _generate_classic_ats(
    doc,
    data
):

    _set_page(
        doc,
        1.4,
        1.4,
        1.8,
        1.8
    )

    _set_doc_defaults(
        doc,
        "Arial",
        9.3
    )

    # NAME
    p = doc.add_paragraph()

    p.paragraph_format.space_after = Pt(
        1
    )

    name = p.add_run(
        data["name"].upper()
    )

    name.bold = True

    name.font.name = "Arial"

    name.font.size = Pt(
        18
    )

    name.font.color.rgb = _rgb(
        BLACK
    )

    # CONTACT
    contact = doc.add_paragraph(
        data["contact"]
    )

    contact.paragraph_format.space_after = Pt(
        5
    )

    if contact.runs:

        contact.runs[0].font.name = (
            "Arial"
        )

        contact.runs[0].font.size = Pt(
            8.5
        )

        contact.runs[0].font.color.rgb = _rgb(
            SLATE
        )

    _paragraph_bottom_border(
        contact,
        BLACK,
        "8"
    )

    def heading(title):

        p = doc.add_paragraph()

        p.paragraph_format.space_before = Pt(
            8
        )

        p.paragraph_format.space_after = Pt(
            3
        )

        r = p.add_run(
            title.upper()
        )

        r.bold = True

        r.font.name = "Arial"

        r.font.size = Pt(
            10
        )

        r.font.color.rgb = _rgb(
            BLACK
        )

        _paragraph_bottom_border(
            p,
            MID_GRAY,
            "5"
        )

        _keep_with_next(
            p
        )

    # SUMMARY
    if data["summary"]:

        heading(
            "Professional Summary"
        )

        p = doc.add_paragraph(
            data["summary"]
        )

        p.paragraph_format.space_after = Pt(
            3
        )

        p.paragraph_format.line_spacing = 1.05

        p.runs[0].font.size = Pt(
            9.1
        )

    # EXPERIENCE
    if data["experience"]:

        heading(
            "Professional Experience"
        )

        for job in data["experience"]:

            _add_job_header(
                doc,
                job,
                BLACK
            )

            for bullet in job["bullets"][:5]:

                _add_bullet(
                    doc,
                    bullet,
                    BLACK,
                    9
                )

    # EDUCATION
    if data["education"]:

        heading(
            "Education"
        )

        for edu in data["education"]:

            table = doc.add_table(
                rows=1,
                cols=2
            )

            table.autofit = False

            table.columns[0].width = Cm(
                12.5
            )

            table.columns[1].width = Cm(
                4.6
            )

            _remove_table_borders(
                table
            )

            left = table.cell(
                0,
                0
            )

            right = table.cell(
                0,
                1
            )

            p = left.paragraphs[0]

            degree = p.add_run(
                edu["degree"]
                or edu["institution"]
            )

            degree.bold = True

            degree.font.size = Pt(
                9.5
            )

            if (
                edu["degree"]
                and edu["institution"]
            ):

                ip = left.add_paragraph(
                    edu["institution"]
                )

                ip.paragraph_format.space_before = Pt(
                    0
                )

                ip.paragraph_format.space_after = Pt(
                    1
                )

                ip.runs[0].font.size = Pt(
                    8.7
                )

                ip.runs[0].font.color.rgb = _rgb(
                    SLATE
                )

            rp = right.paragraphs[0]

            rp.alignment = (
                WD_ALIGN_PARAGRAPH.RIGHT
            )

            details = []

            if edu["year"]:
                details.append(
                    edu["year"]
                )

            if edu["gpa"]:
                details.append(
                    f"CGPA/GPA: {edu['gpa']}"
                )

            rr = rp.add_run(
                " | ".join(
                    details
                )
            )

            rr.font.size = Pt(
                8.4
            )

            rr.font.color.rgb = _rgb(
                SLATE
            )

    # SKILLS
    if data["skills"]:

        heading(
            "Core Skills"
        )

        p = doc.add_paragraph(
            "  •  ".join(
                data["skills"]
            )
        )

        p.paragraph_format.space_after = Pt(
            2
        )

        p.runs[0].font.size = Pt(
            9
        )

    # PROJECTS
    if data["projects"]:

        heading(
            "Projects"
        )

        for project in data["projects"][:4]:

            p = doc.add_paragraph()

            p.paragraph_format.space_before = Pt(
                2
            )

            p.paragraph_format.space_after = Pt(
                1
            )

            r = p.add_run(
                project["name"]
            )

            r.bold = True

            r.font.size = Pt(
                9.5
            )

            if project["tech"]:

                tech = p.add_run(
                    f" | {project['tech']}"
                )

                tech.font.size = Pt(
                    8.5
                )

                tech.font.color.rgb = _rgb(
                    SLATE
                )

            if project["description"]:

                _add_bullet(
                    doc,
                    project["description"],
                    BLACK,
                    9
                )

            if project["outcome"]:

                _add_bullet(
                    doc,
                    f"Outcome: {project['outcome']}",
                    BLACK,
                    9
                )

    # CERTIFICATIONS
    if data["certifications"]:

        heading(
            "Certifications"
        )

        for cert in data["certifications"][:8]:

            _add_bullet(
                doc,
                cert,
                BLACK,
                9
            )


# ============================================================
# TEMPLATE 2 — MODERN PROFESSIONAL
# ============================================================

def _generate_modern_professional(
    doc,
    data
):

    _set_page(
        doc,
        1.2,
        1.3,
        1.45,
        1.45
    )

    _set_doc_defaults(
        doc,
        "Aptos",
        9.2
    )

    # DARK HEADER
    header = doc.add_table(
        rows=1,
        cols=1
    )

    header.autofit = False

    header.columns[0].width = Cm(
        18
    )

    _remove_table_borders(
        header
    )

    cell = header.cell(
        0,
        0
    )

    _set_cell_bg(
        cell,
        NAVY
    )

    _set_cell_margins(
        cell,
        220,
        260,
        220,
        260
    )

    p = cell.paragraphs[0]

    name = p.add_run(
        data["name"].upper()
    )

    name.bold = True

    name.font.size = Pt(
        21
    )

    name.font.color.rgb = _rgb(
        WHITE
    )

    if data["target_role"]:

        role_p = cell.add_paragraph()

        role_p.paragraph_format.space_before = Pt(
            0
        )

        role_p.paragraph_format.space_after = Pt(
            3
        )

        role = role_p.add_run(
            data["target_role"].upper()
        )

        role.bold = True

        role.font.size = Pt(
            9.5
        )

        role.font.color.rgb = _rgb(
            (165, 180, 252)
        )

    contact_p = cell.add_paragraph()

    contact_p.paragraph_format.space_before = Pt(
        1
    )

    contact_p.paragraph_format.space_after = Pt(
        0
    )

    contact = contact_p.add_run(
        data["contact"]
    )

    contact.font.size = Pt(
        8.5
    )

    contact.font.color.rgb = _rgb(
        (226, 232, 240)
    )

    def heading(title):

        p = doc.add_paragraph()

        p.paragraph_format.space_before = Pt(
            9
        )

        p.paragraph_format.space_after = Pt(
            3
        )

        r = p.add_run(
            title.upper()
        )

        r.bold = True

        r.font.size = Pt(
            9.7
        )

        r.font.color.rgb = _rgb(
            INDIGO
        )

        _paragraph_bottom_border(
            p,
            (199, 210, 254),
            "7"
        )

        _keep_with_next(
            p
        )

    # PROFILE
    if data["summary"]:

        heading(
            "Professional Profile"
        )

        p = doc.add_paragraph(
            data["summary"]
        )

        p.paragraph_format.line_spacing = 1.07

        p.paragraph_format.space_after = Pt(
            3
        )

        p.runs[0].font.size = Pt(
            9.2
        )

    # EXPERIENCE
    if data["experience"]:

        heading(
            "Experience"
        )

        for job in data["experience"]:

            _add_job_header(
                doc,
                job,
                INDIGO
            )

            for bullet in job["bullets"][:5]:

                _add_bullet(
                    doc,
                    bullet,
                    INDIGO,
                    9
                )

    # SKILLS
    if data["skills"]:

        heading(
            "Core Skills"
        )

        skills = data["skills"][:18]

        rows = (
            len(skills) + 2
        ) // 3

        table = doc.add_table(
            rows=rows,
            cols=3
        )

        table.autofit = False

        _remove_table_borders(
            table
        )

        for index, skill in enumerate(
            skills
        ):

            cell = table.cell(
                index // 3,
                index % 3
            )

            _set_cell_bg(
                cell,
                INDIGO_LIGHT
            )

            _set_cell_margins(
                cell,
                75,
                100,
                75,
                100
            )

            p = cell.paragraphs[0]

            p.paragraph_format.space_after = Pt(
                0
            )

            r = p.add_run(
                skill
            )

            r.font.size = Pt(
                8.5
            )

            r.font.color.rgb = _rgb(
                NAVY
            )

    # EDUCATION
    if data["education"]:

        heading(
            "Education"
        )

        for edu in data["education"]:

            table = doc.add_table(
                rows=1,
                cols=2
            )

            table.autofit = False

            table.columns[0].width = Cm(
                12.4
            )

            table.columns[1].width = Cm(
                4.8
            )

            _remove_table_borders(
                table
            )

            left = table.cell(
                0,
                0
            )

            right = table.cell(
                0,
                1
            )

            p = left.paragraphs[0]

            degree = p.add_run(
                edu["degree"]
                or edu["institution"]
            )

            degree.bold = True

            degree.font.size = Pt(
                9.5
            )

            degree.font.color.rgb = _rgb(
                NAVY
            )

            if (
                edu["degree"]
                and edu["institution"]
            ):

                ip = left.add_paragraph(
                    edu["institution"]
                )

                ip.paragraph_format.space_before = Pt(
                    0
                )

                ip.paragraph_format.space_after = Pt(
                    1
                )

                ip.runs[0].font.size = Pt(
                    8.6
                )

                ip.runs[0].font.color.rgb = _rgb(
                    MUTED
                )

            rp = right.paragraphs[0]

            rp.alignment = (
                WD_ALIGN_PARAGRAPH.RIGHT
            )

            details = []

            if edu["year"]:
                details.append(
                    edu["year"]
                )

            if edu["gpa"]:
                details.append(
                    f"CGPA/GPA: {edu['gpa']}"
                )

            dr = rp.add_run(
                " | ".join(
                    details
                )
            )

            dr.font.size = Pt(
                8.3
            )

            dr.font.color.rgb = _rgb(
                MUTED
            )

    # PROJECTS
    if data["projects"]:

        heading(
            "Selected Projects"
        )

        for project in data["projects"][:4]:

            p = doc.add_paragraph()

            p.paragraph_format.space_before = Pt(
                2
            )

            p.paragraph_format.space_after = Pt(
                1
            )

            name = p.add_run(
                project["name"]
            )

            name.bold = True

            name.font.size = Pt(
                9.5
            )

            name.font.color.rgb = _rgb(
                NAVY
            )

            if project["tech"]:

                tech = p.add_run(
                    f"  |  {project['tech']}"
                )

                tech.font.size = Pt(
                    8.4
                )

                tech.font.color.rgb = _rgb(
                    INDIGO
                )

            if project["description"]:

                _add_bullet(
                    doc,
                    project["description"],
                    INDIGO,
                    9
                )

            if project["outcome"]:

                _add_bullet(
                    doc,
                    f"Outcome: {project['outcome']}",
                    INDIGO,
                    9
                )

    # CERTIFICATIONS
    if data["certifications"]:

        heading(
            "Certifications"
        )

        for cert in data["certifications"][:8]:

            _add_bullet(
                doc,
                cert,
                INDIGO,
                9
            )


# ============================================================
# TEMPLATE 3 — EXECUTIVE MINIMAL
# ============================================================

def _generate_executive_minimal(
    doc,
    data
):

    _set_page(
        doc,
        1.8,
        1.7,
        2.2,
        2.2
    )

    _set_doc_defaults(
        doc,
        "Aptos",
        9.4
    )

    # CENTERED NAME
    p = doc.add_paragraph()

    p.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    p.paragraph_format.space_after = Pt(
        2
    )

    name = p.add_run(
        data["name"].upper()
    )

    name.bold = True

    name.font.size = Pt(
        22
    )

    name.font.color.rgb = _rgb(
        NAVY
    )

    # ROLE
    if data["target_role"]:

        role_p = doc.add_paragraph()

        role_p.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        role_p.paragraph_format.space_before = Pt(
            0
        )

        role_p.paragraph_format.space_after = Pt(
            2
        )

        role = role_p.add_run(
            data["target_role"].upper()
        )

        role.bold = True

        role.font.size = Pt(
            9.5
        )

        role.font.color.rgb = _rgb(
            GOLD
        )

    # CONTACT
    contact = doc.add_paragraph(
        data["contact"]
    )

    contact.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
    )

    contact.paragraph_format.space_after = Pt(
        7
    )

    if contact.runs:

        contact.runs[0].font.size = Pt(
            8.5
        )

        contact.runs[0].font.color.rgb = _rgb(
            MUTED
        )

    _paragraph_bottom_border(
        contact,
        GOLD,
        "7"
    )

    def heading(title):

        p = doc.add_paragraph()

        p.paragraph_format.space_before = Pt(
            11
        )

        p.paragraph_format.space_after = Pt(
            3
        )

        r = p.add_run(
            title.upper()
        )

        r.bold = True

        r.font.size = Pt(
            9.5
        )

        r.font.color.rgb = _rgb(
            GOLD
        )

        _paragraph_bottom_border(
            p,
            MID_GRAY,
            "4"
        )

        _keep_with_next(
            p
        )

    # EXPERIENCE FIRST
    if data["experience"]:

        heading(
            "Professional Experience"
        )

        for job in data["experience"]:

            _add_job_header(
                doc,
                job,
                GOLD,
                executive=True
            )

            for bullet in job["bullets"][:5]:

                _add_bullet(
                    doc,
                    bullet,
                    GOLD,
                    9.1
                )

    # EXECUTIVE PROFILE
    if data["summary"]:

        heading(
            "Executive Profile"
        )

        p = doc.add_paragraph(
            data["summary"]
        )

        p.paragraph_format.line_spacing = 1.08

        p.paragraph_format.space_after = Pt(
            3
        )

        p.runs[0].font.size = Pt(
            9.4
        )

    # CORE COMPETENCIES
    if data["skills"]:

        heading(
            "Core Competencies"
        )

        p = doc.add_paragraph(
            "   ·   ".join(
                data["skills"][:16]
            )
        )

        p.paragraph_format.line_spacing = 1.05

        p.runs[0].font.size = Pt(
            9
        )

    # EDUCATION
    if data["education"]:

        heading(
            "Education"
        )

        for edu in data["education"]:

            table = doc.add_table(
                rows=1,
                cols=2
            )

            _remove_table_borders(
                table
            )

            left = table.cell(
                0,
                0
            )

            right = table.cell(
                0,
                1
            )

            p = left.paragraphs[0]

            degree = p.add_run(
                edu["degree"]
                or edu["institution"]
            )

            degree.bold = True

            degree.font.size = Pt(
                9.5
            )

            if (
                edu["degree"]
                and edu["institution"]
            ):

                ip = left.add_paragraph(
                    edu["institution"]
                )

                ip.paragraph_format.space_before = Pt(
                    0
                )

                ip.runs[0].font.size = Pt(
                    8.6
                )

                ip.runs[0].font.color.rgb = _rgb(
                    MUTED
                )

            rp = right.paragraphs[0]

            rp.alignment = (
                WD_ALIGN_PARAGRAPH.RIGHT
            )

            date = rp.add_run(
                edu["year"]
            )

            date.font.size = Pt(
                8.5
            )

            date.font.color.rgb = _rgb(
                MUTED
            )

    # PROJECTS
    if data["projects"]:

        heading(
            "Selected Projects"
        )

        for project in data["projects"][:3]:

            p = doc.add_paragraph()

            p.paragraph_format.space_after = Pt(
                1
            )

            r = p.add_run(
                project["name"]
            )

            r.bold = True

            r.font.size = Pt(
                9.5
            )

            if project["description"]:

                _add_bullet(
                    doc,
                    project["description"],
                    GOLD,
                    9
                )

    # CREDENTIALS
    if data["certifications"]:

        heading(
            "Credentials"
        )

        p = doc.add_paragraph(
            "   ·   ".join(
                data["certifications"][:6]
            )
        )

        p.runs[0].font.size = Pt(
            8.9
        )


# ============================================================
# TEMPLATE 4 — EARLY CAREER
# ============================================================

def _generate_early_career(
    doc,
    data
):

    _set_page(
        doc,
        1.3,
        1.3,
        1.55,
        1.55
    )

    _set_doc_defaults(
        doc,
        "Aptos",
        9.2
    )

    # SPLIT HEADER
    header = doc.add_table(
        rows=1,
        cols=2
    )

    header.autofit = False

    header.columns[0].width = Cm(
        12.2
    )

    header.columns[1].width = Cm(
        5
    )

    _remove_table_borders(
        header
    )

    left = header.cell(
        0,
        0
    )

    right = header.cell(
        0,
        1
    )

    _set_cell_bg(
        left,
        (248, 250, 252)
    )

    _set_cell_bg(
        right,
        INDIGO
    )

    _set_cell_margins(
        left,
        160,
        180,
        160,
        180
    )

    _set_cell_margins(
        right,
        160,
        160,
        160,
        160
    )

    p = left.paragraphs[0]

    name = p.add_run(
        data["name"].upper()
    )

    name.bold = True

    name.font.size = Pt(
        20
    )

    name.font.color.rgb = _rgb(
        NAVY
    )

    if data["target_role"]:

        role_p = left.add_paragraph()

        role_p.paragraph_format.space_before = Pt(
            1
        )

        role = role_p.add_run(
            f"ASPIRING {data['target_role'].upper()}"
        )

        role.bold = True

        role.font.size = Pt(
            9
        )

        role.font.color.rgb = _rgb(
            PURPLE
        )

    contact_parts = [
        x.strip()
        for x in data["contact"].split("|")
        if x.strip()
    ]

    for index, part in enumerate(
        contact_parts
    ):

        if index == 0:
            cp = right.paragraphs[0]

        else:
            cp = right.add_paragraph()

        cp.paragraph_format.space_after = Pt(
            1
        )

        r = cp.add_run(
            part
        )

        r.font.size = Pt(
            7.8
        )

        r.font.color.rgb = _rgb(
            WHITE
        )

    def heading(title):

        p = doc.add_paragraph()

        p.paragraph_format.space_before = Pt(
            8
        )

        p.paragraph_format.space_after = Pt(
            3
        )

        r = p.add_run(
            title.upper()
        )

        r.bold = True

        r.font.size = Pt(
            9.7
        )

        r.font.color.rgb = _rgb(
            PURPLE
        )

        _paragraph_bottom_border(
            p,
            (221, 214, 254),
            "7"
        )

        _keep_with_next(
            p
        )

    # EDUCATION FIRST
    if data["education"]:

        heading(
            "Education"
        )

        for edu in data["education"]:

            table = doc.add_table(
                rows=1,
                cols=2
            )

            _remove_table_borders(
                table
            )

            left = table.cell(
                0,
                0
            )

            right = table.cell(
                0,
                1
            )

            p = left.paragraphs[0]

            degree = p.add_run(
                edu["degree"]
                or edu["institution"]
            )

            degree.bold = True

            degree.font.size = Pt(
                9.5
            )

            if (
                edu["degree"]
                and edu["institution"]
            ):

                ip = left.add_paragraph(
                    edu["institution"]
                )

                ip.paragraph_format.space_before = Pt(
                    0
                )

                ip.runs[0].font.size = Pt(
                    8.6
                )

                ip.runs[0].font.color.rgb = _rgb(
                    MUTED
                )

            rp = right.paragraphs[0]

            rp.alignment = (
                WD_ALIGN_PARAGRAPH.RIGHT
            )

            details = []

            if edu["year"]:
                details.append(
                    edu["year"]
                )

            if edu["gpa"]:
                details.append(
                    f"CGPA/GPA: {edu['gpa']}"
                )

            date = rp.add_run(
                " | ".join(
                    details
                )
            )

            date.font.size = Pt(
                8.4
            )

            date.font.color.rgb = _rgb(
                MUTED
            )

    # PROJECTS SECOND
    if data["projects"]:

        heading(
            "Projects"
        )

        for project in data["projects"][:4]:

            p = doc.add_paragraph()

            p.paragraph_format.space_after = Pt(
                1
            )

            name = p.add_run(
                project["name"]
            )

            name.bold = True

            name.font.size = Pt(
                9.6
            )

            name.font.color.rgb = _rgb(
                NAVY
            )

            if project["tech"]:

                tech = p.add_run(
                    f"  |  {project['tech']}"
                )

                tech.font.size = Pt(
                    8.4
                )

                tech.font.color.rgb = _rgb(
                    PURPLE
                )

            if project["description"]:

                _add_bullet(
                    doc,
                    project["description"],
                    PURPLE,
                    9
                )

            if project["outcome"]:

                _add_bullet(
                    doc,
                    f"Result: {project['outcome']}",
                    PURPLE,
                    9
                )

    # SKILLS THIRD
    if data["skills"]:

        heading(
            "Skills & Technologies"
        )

        skills = data["skills"][:18]

        rows = (
            len(skills) + 2
        ) // 3

        table = doc.add_table(
            rows=rows,
            cols=3
        )

        _remove_table_borders(
            table
        )

        for index, skill in enumerate(
            skills
        ):

            cell = table.cell(
                index // 3,
                index % 3
            )

            _set_cell_bg(
                cell,
                (245, 243, 255)
            )

            _set_cell_margins(
                cell,
                65,
                90,
                65,
                90
            )

            p = cell.paragraphs[0]

            p.paragraph_format.space_after = Pt(
                0
            )

            r = p.add_run(
                skill
            )

            r.font.size = Pt(
                8.4
            )

            r.font.color.rgb = _rgb(
                NAVY
            )

    # PROFILE
    if data["summary"]:

        heading(
            "Profile"
        )

        p = doc.add_paragraph(
            data["summary"]
        )

        p.paragraph_format.line_spacing = 1.06

        p.runs[0].font.size = Pt(
            9.1
        )

    # EXPERIENCE
    if data["experience"]:

        heading(
            "Experience"
        )

        for job in data["experience"]:

            _add_job_header(
                doc,
                job,
                PURPLE
            )

            for bullet in job["bullets"][:4]:

                _add_bullet(
                    doc,
                    bullet,
                    PURPLE,
                    8.9
                )

    # CERTIFICATIONS
    if data["certifications"]:

        heading(
            "Certifications"
        )

        for cert in data["certifications"][:6]:

            _add_bullet(
                doc,
                cert,
                PURPLE,
                8.9
            )


# ============================================================
# TEMPLATE MAP
# ============================================================

_TEMPLATE_RENDERERS = {

    "Classic ATS":
        _generate_classic_ats,

    "Modern Professional":
        _generate_modern_professional,

    "Executive Minimal":
        _generate_executive_minimal,

    "Early Career":
        _generate_early_career,
}


# ============================================================
# GENERATE DOCX
# ============================================================

def generate_docx(
    candidate: CandidateProfile,
    resume_version: ResumeVersion
) -> bytes:

    doc = Document()

    _set_doc_defaults(
        doc
    )

    data = _build_candidate_data(
        candidate,
        resume_version
    )

    renderer = _TEMPLATE_RENDERERS.get(
        resume_version.template,
        _generate_classic_ats
    )

    renderer(
        doc,
        data
    )

    buf = io.BytesIO()

    doc.save(
        buf
    )

    buf.seek(
        0
    )

    return buf.read()


# ============================================================
# PDF GENERATOR
# ============================================================

def generate_pdf_from_docx(
    docx_bytes: bytes
) -> bytes:
    """
    PDF fallback renderer.

    DOCX remains the primary high-fidelity output.

    For pixel-identical DOCX -> PDF conversion in production,
    use LibreOffice headless or Microsoft Word conversion.
    """

    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        HRFlowable,
    )
    from xml.sax.saxutils import escape

    source_doc = Document(
        io.BytesIO(
            docx_bytes
        )
    )

    output = io.BytesIO()

    pdf = SimpleDocTemplate(
        output,
        pagesize=A4,
        topMargin=1.3 * cm,
        bottomMargin=1.3 * cm,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        title="CareerLens AI Resume",
    )

    name_style = ParagraphStyle(
        "Name",
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=21,
        textColor=colors.HexColor(
            "#0F172A"
        ),
        spaceAfter=4,
    )

    contact_style = ParagraphStyle(
        "Contact",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor(
            "#64748B"
        ),
        spaceAfter=5,
    )

    heading_style = ParagraphStyle(
        "Heading",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=11,
        textColor=colors.HexColor(
            "#4F46E5"
        ),
        spaceBefore=8,
        spaceAfter=3,
    )

    job_style = ParagraphStyle(
        "Job",
        fontName="Helvetica-Bold",
        fontSize=9.4,
        leading=11,
        textColor=colors.HexColor(
            "#0F172A"
        ),
        spaceBefore=4,
        spaceAfter=1,
    )

    body_style = ParagraphStyle(
        "Body",
        fontName="Helvetica",
        fontSize=8.8,
        leading=11,
        textColor=colors.HexColor(
            "#0F172A"
        ),
        spaceAfter=2,
    )

    bullet_style = ParagraphStyle(
        "Bullet",
        fontName="Helvetica",
        fontSize=8.7,
        leading=10.5,
        leftIndent=10,
        firstLineIndent=-7,
        textColor=colors.HexColor(
            "#0F172A"
        ),
        spaceAfter=2,
    )

    story = []

    paragraphs = [
        p
        for p in source_doc.paragraphs
        if p.text.strip()
    ]

    section_words = {
        "PROFESSIONAL SUMMARY",
        "PROFESSIONAL PROFILE",
        "PROFESSIONAL EXPERIENCE",
        "EXPERIENCE",
        "EDUCATION",
        "CORE SKILLS",
        "CORE COMPETENCIES",
        "PROJECTS",
        "SELECTED PROJECTS",
        "CERTIFICATIONS",
        "CREDENTIALS",
        "SKILLS & TECHNOLOGIES",
        "PROFILE",
        "EXECUTIVE PROFILE",
    }

    for index, paragraph in enumerate(
        paragraphs
    ):

        text = _clean_text(
            paragraph.text
        )

        if not text:
            continue

        safe_text = escape(
            text
        )

        upper = text.upper()

        max_size = 0

        is_bold = False

        for run in paragraph.runs:

            if run.bold:
                is_bold = True

            if run.font.size:

                max_size = max(
                    max_size,
                    run.font.size.pt
                )

        if (
            index == 0
            or max_size >= 17
        ):

            story.append(
                Paragraph(
                    safe_text,
                    name_style
                )
            )

        elif upper in section_words:

            story.append(
                Spacer(
                    1,
                    2
                )
            )

            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.6,
                    color=colors.HexColor(
                        "#C7D2FE"
                    ),
                    spaceBefore=1,
                    spaceAfter=2,
                )
            )

            story.append(
                Paragraph(
                    safe_text,
                    heading_style
                )
            )

        elif text.startswith((
            "•",
            "▪",
            "◦",
            "→",
            "▸",
            "-"
        )):

            clean = escape(
                _strip_bullet(
                    text
                )
            )

            story.append(
                Paragraph(
                    f"• {clean}",
                    bullet_style
                )
            )

        elif is_bold:

            story.append(
                Paragraph(
                    safe_text,
                    job_style
                )
            )

        elif (
            "@"
            in text
            or "linkedin.com"
            in text
        ):

            story.append(
                Paragraph(
                    safe_text,
                    contact_style
                )
            )

        else:

            story.append(
                Paragraph(
                    safe_text,
                    body_style
                )
            )

    pdf.build(
        story
    )

    output.seek(
        0
    )

    return output.read()