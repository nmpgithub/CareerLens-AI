"""
CareerLens AI — AI Resume Studio
Generate role-targeted, verified resumes with 4 distinct templates.
"""
import streamlit as st
import sys, os
from html import escape
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="AI Resume Studio | CareerLens AI",
    page_icon=":material/edit_note:",
    layout="wide",
)

from pypdf import PdfReader

from core.ui_components import (
    inject_css, sidebar_branding, page_header, section_header,
    skill_chips, agent_activity_panel, verification_status,
    notice, pill, icon, rich_text,
)
from core.agents import run_agent_workflow
from core.document_generator import generate_docx, generate_pdf_from_docx
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

page_header(
    "AI Resume Studio",
    "Start from your analyzed resume or upload a PDF, then pick a target role and a template. "
    "CareerLens AI optimizes your content, verifies factual accuracy and generates a "
    "DOCX or PDF resume ready to download.",
)

# ─────────────────────────────────────────────
# STEP 1: RESUME INPUT
# ─────────────────────────────────────────────
section_header("", "Your resume", "Use the resume you analyzed earlier or upload a PDF.")

resume_source = st.radio(
    "Resume source",
    ["Use previously analyzed resume", "Upload new resume"],
    horizontal=True,
    key="studio_resume_source",
)

resume_text = ""
if resume_source == "Upload new resume":
    uploaded = st.file_uploader("Upload resume PDF", type=["pdf"], key="studio_upload")
    if uploaded:
        try:
            reader = PdfReader(uploaded)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    resume_text += text + "\n"
            st.session_state["resume_text"] = resume_text
        except Exception as e:
            st.error(f"Could not read PDF: {e}")

if resume_source == "Use previously analyzed resume" and "resume_text" in st.session_state:
    resume_text = st.session_state["resume_text"]
    notice("Using your resume from Resume Analyzer", "", tone="info")

# Allow manual text input / editing
if resume_text:
    with st.expander("Review or edit the extracted resume text"):
        resume_text = st.text_area(
            "Resume content (edit if needed)",
            value=resume_text,
            height=250,
            key="studio_resume_text",
        )

# ─────────────────────────────────────────────
# STEP 2: TARGET ROLE
# ─────────────────────────────────────────────
section_header("", "Role and job description", "")
target_role = st.selectbox(
    "Target role",
    SUPPORTED_ROLES,
    key="studio_role",
    index=SUPPORTED_ROLES.index(st.session_state.get("target_role", SUPPORTED_ROLES[0]))
    if st.session_state.get("target_role") in SUPPORTED_ROLES else 0,
)

# Optional JD
with st.expander("Optional: add a job description for JD-targeted optimization"):
    jd_text = st.text_area(
        "Paste job description (optional, improves keyword alignment)",
        height=150,
        key="studio_jd",
        value=st.session_state.get("jd_text", ""),
    )

# ─────────────────────────────────────────────
# STEP 3: TEMPLATE SELECTION
# ─────────────────────────────────────────────
section_header("", "Choose a template", "Each template produces a genuinely different document.")

templates = {
    "Classic ATS": {
        "icon": "file-text",
        "desc": "Single-column, maximum ATS readability. Best for corporate and conservative industries.",
        "traits": ["Maximum ATS score", "Single column", "Clean typography", "Corporate-ready"],
        "color": "#0f172a",
    },
    "Modern Professional": {
        "icon": "bar-chart",
        "desc": "Contemporary two-tone design with purple header. Ideal for analytics, tech, and business roles.",
        "traits": ["Purple accent header", "Modern hierarchy", "Role-targeted", "Tech/Analytics"],
        "color": "#4f46e5",
    },
    "Executive Minimal": {
        "icon": "pen",
        "desc": "Premium minimal design. Experience-led hierarchy for experienced professionals.",
        "traits": ["Premium spacing", "Experience-first", "Leadership focus", "Minimal elegance"],
        "color": "#7c3aed",
    },
    "Early Career": {
        "icon": "map",
        "desc": "Education and projects emphasized first. Perfect for students and recent graduates.",
        "traits": ["Education-first", "Project emphasis", "Skills highlighted", "Student-friendly"],
        "color": "#6366f1",
    },
}

tmpl_cols = st.columns(4)
selected_template = st.session_state.get("studio_template", "Classic ATS")

for i, (tmpl_name, tmpl_info) in enumerate(templates.items()):
    with tmpl_cols[i]:
        is_selected = selected_template == tmpl_name
        selected_pill = pill("Selected", "blue") if is_selected else ""
        trait_tags = "".join(f'<span class="cl-tag">{escape(t)}</span>' for t in tmpl_info["traits"])

        # One bordered card per template with its Select button as the footer;
        # the cards stretch to equal height so the buttons line up.
        with st.container(border=True, height="stretch"):
            st.html(
                '<div class="cl-stack">'
                '<div class="cl-row">'
                f'<div class="cl-agent-icon">{icon(tmpl_info["icon"], 18)}</div>'
                f'{selected_pill}'
                '</div>'
                f'<div><div class="cl-card-title">{escape(tmpl_name)}</div>'
                f'<div class="cl-card-body cl-small">{escape(tmpl_info["desc"])}</div></div>'
                f'<div class="cl-tags">{trait_tags}</div>'
                '</div>'
            )
            st.space("stretch")

            if st.button(f"Select {tmpl_name}", key=f"tmpl_{i}", use_container_width=True):
                st.session_state["studio_template"] = tmpl_name
                selected_template = tmpl_name
                st.rerun()

# ─────────────────────────────────────────────
# GENERATE BUTTON
# ─────────────────────────────────────────────
st.html('<hr class="cl-divider">')
# Selected template summary, right above the action it applies to
st.html(
    f'<p class="cl-text">{icon(templates[selected_template]["icon"], 18)} '
    f'<strong>{escape(selected_template)}</strong> template for '
    f'<strong>{escape(str(target_role))}</strong></p>'
)
generate_btn = st.button("Generate resume", type="primary")

# ─────────────────────────────────────────────
# GENERATION WORKFLOW
# ─────────────────────────────────────────────
if generate_btn:
    if not resume_text.strip():
        st.warning("Please provide your resume first.")
    else:
        with st.spinner("Running Resume Optimization Agent + Verification Agent..."):
            # Use existing state if available
            existing_state = None
            if "cl_state" in st.session_state:
                from core.models import CareerLensState
                try:
                    existing_state = CareerLensState(**st.session_state["cl_state"])
                except Exception:
                    pass

            state = run_agent_workflow(
                intent="generate_resume",
                target_role=target_role,
                resume_text=resume_text,
                jd_text=jd_text if jd_text else "",
                selected_template=selected_template,
                existing_state=existing_state,
            )

        st.session_state["cl_state"] = state.model_dump()
        st.session_state["agent_executions"] = [e.model_dump() for e in state.agent_executions]
        st.session_state["generated_state"] = state.model_dump()

        if state.error:
            st.error(f"Generation error: {state.error}")
        else:
            st.success(f"Resume generated using {selected_template} template for {target_role}.")

# ─────────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────────
if "generated_state" in st.session_state:
    from core.models import CareerLensState
    state = CareerLensState(**st.session_state["generated_state"])

    if state.resume_version is None:
        st.stop()

    rv = state.resume_version
    profile = state.candidate_profile

    st.html('<hr class="cl-divider">')

    # ── VERIFICATION ─────────────────────────────────────
    section_header("", "Factual accuracy check")
    if state.verification:
        verification_status(state.verification)
    else:
        notice("Verification will run after generation.", "", tone="info")

    # ── RESUME PREVIEW ───────────────────────────────────
    st.html('<hr class="cl-divider">')
    section_header("", f"Generated resume: {escape(str(rv.template))}")

    with st.container(border=True):
        # Professional summary
        if rv.summary:
            st.html(
                '<div class="cl-card-title">Professional summary</div>'
                f'<div class="cl-measure cl-wrap">{rich_text(rv.summary)}</div>'
            )

        # Prioritized skills
        if rv.prioritized_skills:
            st.markdown("**Prioritized skills for this role**")
            skill_chips(rv.prioritized_skills[:15], "default")

        # Experience bullets
        if rv.experience_bullets:
            st.markdown("**Optimized experience**")
            for company, bullets in rv.experience_bullets.items():
                if bullets:
                    bullet_rows = "".join(
                        f'<li>{icon("arrow-right", 18)}<div class="cl-wrap">{rich_text(bullet)}</div></li>'
                        for bullet in bullets
                    )
                    st.html(
                        f'<div class="cl-card-title cl-wrap">{escape(str(company))}</div>'
                        f'<ul class="cl-list cl-measure">{bullet_rows}</ul>'
                    )

        # Generation notes
        if rv.generation_notes:
            st.html(
                f'<div class="cl-note cl-measure cl-wrap">{rich_text(rv.generation_notes)}</div>'
            )

    # ── DOWNLOAD BUTTONS ─────────────────────────────────
    st.html('<hr class="cl-divider">')
    section_header("", "Download your resume")

    if profile is not None:
        try:
            docx_bytes = generate_docx(profile, rv)

            d1, d2, d3 = st.columns([1, 1, 2])
            with d1:
                st.download_button(
                    label="Download DOCX",
                    data=docx_bytes,
                    file_name=f"{profile.name or 'Resume'}_{rv.target_role.replace(' ', '_')}_{rv.template.replace(' ', '_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                    icon=":material/download:",
                )

            with d2:
                try:
                    pdf_bytes = generate_pdf_from_docx(docx_bytes)
                    st.download_button(
                        label="Download PDF",
                        data=pdf_bytes,
                        file_name=f"{profile.name or 'Resume'}_{rv.target_role.replace(' ', '_')}_{rv.template.replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        icon=":material/download:",
                    )
                except Exception as pdf_err:
                    st.caption(f"PDF generation: {str(pdf_err)[:80]}")

            with d3:
                notice(
                    "Document ready",
                    f"Template: {escape(str(rv.template))} · Role: {escape(str(rv.target_role))}",
                    tone="success",
                )

        except Exception as e:
            st.error(f"Document generation error: {str(e)[:200]}")

    # ── AGENT ACTIVITY ───────────────────────────────────
    st.html('<hr class="cl-divider">')
    with st.expander("Agent activity log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
