"""
CareerLens AI — AI Resume Studio
Generate role-targeted, verified resumes with 4 distinct templates.
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="AI Resume Studio | CareerLens AI",
    page_icon="✨",
    layout="wide",
)

from pypdf import PdfReader

from core.ui_components import (
    inject_css, sidebar_branding, hero_banner, section_header,
    skill_chips, agent_activity_panel, verification_status, empty_state,
)
from core.agents import run_agent_workflow
from core.document_generator import generate_docx, generate_pdf_from_docx
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

hero_banner(
    badge="AI Resume Studio",
    title="Generate your perfect",
    title_highlight="role-targeted resume.",
    subtitle=(
        "Upload your resume, select a target role and template. "
        "CareerLens AI will optimize your content, verify factual accuracy, "
        "and generate a professional DOCX/PDF resume — ready to download."
    ),
)

# ─────────────────────────────────────────────
# STEP 1: RESUME INPUT
# ─────────────────────────────────────────────
section_header("Step 1", "Your Resume", "Upload a PDF or use the previously analyzed one.")

resume_source = st.radio(
    "Resume source",
    ["Use previously analyzed resume", "Upload new resume"],
    horizontal=True,
    key="studio_resume_source",
)

resume_text = ""
if resume_source == "Upload new resume":
    uploaded = st.file_uploader("Upload Resume PDF", type=["pdf"], key="studio_upload")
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
    st.info("Using previously uploaded resume from Resume Analyzer.")

# Allow manual text input / editing
if resume_text:
    with st.expander("Review/Edit Extracted Resume Text"):
        resume_text = st.text_area(
            "Resume content (edit if needed)",
            value=resume_text,
            height=250,
            key="studio_resume_text",
        )

# ─────────────────────────────────────────────
# STEP 2: TARGET ROLE
# ─────────────────────────────────────────────
section_header("Step 2", "Target Role", "")
target_role = st.selectbox(
    "Target Role",
    SUPPORTED_ROLES,
    key="studio_role",
    index=SUPPORTED_ROLES.index(st.session_state.get("target_role", SUPPORTED_ROLES[0]))
    if st.session_state.get("target_role") in SUPPORTED_ROLES else 0,
)

# Optional JD
with st.expander("Optional: Add Job Description for JD-Targeted Optimization"):
    jd_text = st.text_area(
        "Paste job description (optional — improves keyword alignment)",
        height=150,
        key="studio_jd",
        value=st.session_state.get("jd_text", ""),
    )

# ─────────────────────────────────────────────
# STEP 3: TEMPLATE SELECTION
# ─────────────────────────────────────────────
section_header("Step 3", "Choose Resume Template", "Each template produces a genuinely different document.")

templates = {
    "Classic ATS": {
        "icon": "📋",
        "desc": "Single-column, maximum ATS readability. Best for corporate and conservative industries.",
        "traits": ["Maximum ATS score", "Single column", "Clean typography", "Corporate-ready"],
        "color": "#0f172a",
    },
    "Modern Professional": {
        "icon": "💼",
        "desc": "Contemporary two-tone design with purple header. Ideal for analytics, tech, and business roles.",
        "traits": ["Purple accent header", "Modern hierarchy", "Role-targeted", "Tech/Analytics"],
        "color": "#4f46e5",
    },
    "Executive Minimal": {
        "icon": "👔",
        "desc": "Premium minimal design. Experience-led hierarchy for experienced professionals.",
        "traits": ["Premium spacing", "Experience-first", "Leadership focus", "Minimal elegance"],
        "color": "#7c3aed",
    },
    "Early Career": {
        "icon": "🎓",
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
        border_style = "2px solid #4f46e5" if is_selected else "1px solid #e2e8f0"
        bg_style = "#eef2ff" if is_selected else "white"

        st.markdown(f"""
        <div style="background:{bg_style};border:{border_style};border-radius:16px;padding:1.25rem;text-align:center;min-height:200px;cursor:pointer;">
            <div style="font-size:2rem;margin-bottom:0.5rem;">{tmpl_info['icon']}</div>
            <div style="font-weight:700;color:#0f172a;margin-bottom:0.5rem;">{tmpl_name}</div>
            <div style="color:#64748b;font-size:0.8rem;margin-bottom:0.75rem;">{tmpl_info['desc']}</div>
            {''.join([f'<div style="display:inline-block;margin:2px 2px;padding:2px 8px;background:#f1f5f9;border-radius:999px;font-size:0.68rem;color:#64748b;">{t}</div>' for t in tmpl_info['traits']])}
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"Select {tmpl_name}", key=f"tmpl_{i}", use_container_width=True):
            st.session_state["studio_template"] = tmpl_name
            selected_template = tmpl_name
            st.rerun()

# Display selected template
st.markdown(f"""
<div class="cl-banner">
    <strong>Selected Template:</strong> {templates[selected_template]['icon']} {selected_template} — {templates[selected_template]['desc']}
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# GENERATE BUTTON
# ─────────────────────────────────────────────
st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
_, gen_col, _ = st.columns([2, 2, 2])
with gen_col:
    generate_btn = st.button("✨ Generate AI Resume", type="primary", use_container_width=True)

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
            st.success(f"Resume generated using {selected_template} template for {target_role}!")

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

    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)

    # ── VERIFICATION ─────────────────────────────────────
    section_header("Verification", "Factual Accuracy Check")
    if state.verification:
        verification_status(state.verification)
    else:
        st.info("Verification will run after generation.")

    # ── RESUME PREVIEW ───────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("Resume Preview", f"Generated Resume — {rv.template}", rv.generation_notes)

    with st.expander("📄 View Generated Resume Content", expanded=True):
        # Professional summary
        if rv.summary:
            st.markdown(f"""
            <div class="cl-card">
                <div style="font-size:0.72rem;color:#6366f1;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:6px;">Professional Summary</div>
                <div style="color:#374151;font-size:0.9rem;line-height:1.6;">{rv.summary}</div>
            </div>
            """, unsafe_allow_html=True)

        # Prioritized skills
        if rv.prioritized_skills:
            st.markdown("**Prioritized Skills (for this role)**")
            skill_chips(rv.prioritized_skills[:15], "default")

        # Experience bullets
        if rv.experience_bullets:
            st.markdown("**Optimized Experience**")
            for company, bullets in rv.experience_bullets.items():
                if bullets:
                    st.markdown(f"**{company}**")
                    for bullet in bullets:
                        st.markdown(f"→ {bullet}")

        # Generation notes
        if rv.generation_notes:
            st.markdown(f"""
            <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:0.75rem 1rem;font-size:0.82rem;color:#64748b;margin-top:1rem;">
                ℹ️ {rv.generation_notes}
            </div>
            """, unsafe_allow_html=True)

    # ── DOWNLOAD BUTTONS ─────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("Download", "Get Your Resume Document")

    if profile is not None:
        try:
            docx_bytes = generate_docx(profile, rv)

            d1, d2, d3 = st.columns([1, 1, 2])
            with d1:
                st.download_button(
                    label="⬇️ Download DOCX",
                    data=docx_bytes,
                    file_name=f"{profile.name or 'Resume'}_{rv.target_role.replace(' ', '_')}_{rv.template.replace(' ', '_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )

            with d2:
                try:
                    pdf_bytes = generate_pdf_from_docx(docx_bytes)
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_bytes,
                        file_name=f"{profile.name or 'Resume'}_{rv.target_role.replace(' ', '_')}_{rv.template.replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                except Exception as pdf_err:
                    st.caption(f"PDF generation: {str(pdf_err)[:80]}")

            with d3:
                st.markdown(f"""
                <div style="padding:0.75rem;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;font-size:0.85rem;color:#166534;">
                    <strong>✅ Document ready</strong><br>
                    Template: {rv.template} · Role: {rv.target_role}
                </div>
                """, unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Document generation error: {str(e)[:200]}")

    # ── AGENT ACTIVITY ───────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    with st.expander("Agent Activity Log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
