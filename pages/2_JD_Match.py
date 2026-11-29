"""
CareerLens AI — JD Match Page
Compare resume against job description with transparent scoring.
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="JD Match | CareerLens AI",
    page_icon="🎯",
    layout="wide",
)

import plotly.graph_objects as go
from pypdf import PdfReader

from core.ui_components import (
    inject_css, sidebar_branding, hero_banner, section_header,
    skill_chips, score_display, agent_activity_panel, empty_state,
    verification_status,
)
from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

hero_banner(
    badge="JD Match Analyzer",
    title="Does your profile match",
    title_highlight="this job description?",
    subtitle=(
        "Paste a job description to get a transparent, weighted match score. "
        "CareerLens extracts required skills, qualifications, and ATS keywords, "
        "then compares them against your resume — with full score breakdown."
    ),
)

# ─────────────────────────────────────────────
# INPUTS
# ─────────────────────────────────────────────
section_header("Step 1", "Provide Your Resume", "")

# Resume input
resume_source = st.radio(
    "Resume source",
    ["Use previously analyzed resume", "Upload new resume"],
    horizontal=True,
)

resume_text = ""
if resume_source == "Upload new resume":
    uploaded = st.file_uploader("Upload Resume PDF", type=["pdf"])
    if uploaded:
        try:
            reader = PdfReader(uploaded)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    resume_text += text + "\n"
        except Exception as e:
            st.error(f"Could not read PDF: {e}")
elif "resume_text" in st.session_state:
    resume_text = st.session_state["resume_text"]
    st.info("Using resume from Resume Analyzer. Upload a new one above to change.")

section_header("Step 2", "Paste Job Description", "")
target_role = st.selectbox("Target Role", SUPPORTED_ROLES, key="jd_role")
jd_text = st.text_area(
    "Paste the full job description here",
    height=250,
    placeholder="Paste the job description text here...\n\nInclude responsibilities, requirements, and qualifications for best results.",
)

_, btn_col, _ = st.columns([2, 1, 2])
with btn_col:
    analyze_jd = st.button("🎯 Analyze JD Match", type="primary", use_container_width=True)

# ─────────────────────────────────────────────
# RUN ANALYSIS
# ─────────────────────────────────────────────
if analyze_jd:
    if not resume_text.strip():
        st.warning("Please provide your resume first.")
    elif not jd_text.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("Running JD Match Agent..."):
            # Try to use existing profile from session
            existing_state = None
            if "cl_state" in st.session_state:
                from core.models import CareerLensState
                try:
                    existing_state = CareerLensState(**st.session_state["cl_state"])
                except Exception:
                    pass

            state = run_agent_workflow(
                intent="analyze_jd",
                target_role=target_role,
                resume_text=resume_text,
                jd_text=jd_text,
                existing_state=existing_state,
            )

        st.session_state["cl_state"] = state.model_dump()
        st.session_state["agent_executions"] = [
            e.model_dump() for e in state.agent_executions
        ]
        st.session_state["resume_text"] = resume_text
        st.session_state["jd_text"] = jd_text
        st.success("JD analysis complete!")

# ─────────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────────
if "cl_state" in st.session_state:
    from core.models import CareerLensState
    state = CareerLensState(**st.session_state["cl_state"])

    if state.jd_match is None or state.jd_analysis is None:
        empty_state("🎯", "No JD analysis yet", "Paste a job description above and click Analyze.")
        st.stop()

    jd = state.jd_analysis
    match = state.jd_match

    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)

    # ── MATCH SCORE ─────────────────────────────────────
    section_header("Match Analysis", "JD Match Score", "Transparent weighted scoring: 60% required skills + 20% preferred + 10% experience + 10% qualifications.")

    tier = "Strong Match" if match.match_score >= 70 else "Moderate Match" if match.match_score >= 50 else "Low Match"
    score_display(
        score=match.match_score,
        tier=tier,
        description=match.score_explanation,
    )

    # Score breakdown
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Match Score", f"{match.match_score:.1f}%")
    s2.metric("Requirements Matched", len(match.matched_requirements))
    s3.metric("Requirements Missing", len(match.missing_requirements))
    s4.metric("ATS Keywords Missing", len(match.missing_ats_keywords))

    # ── JD EXTRACTED ────────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("JD Intelligence", "What Was Extracted from the Job Description")

    jd_col1, jd_col2 = st.columns(2)

    with jd_col1:
        st.markdown(f"""
        <div class="cl-card">
            <div style="font-size:0.72rem;color:#6366f1;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px;">Job Details</div>
            <div><strong>Role:</strong> {jd.role_title or "Not specified"}</div>
            <div><strong>Seniority:</strong> {jd.seniority_level}</div>
            <div><strong>Experience Required:</strong> {', '.join(jd.experience_requirements) or "Not specified"}</div>
        </div>
        """, unsafe_allow_html=True)

        if jd.required_skills:
            st.markdown("**Required Skills**")
            skill_chips(jd.required_skills[:12], "default")

        if jd.preferred_skills:
            st.markdown("**Preferred Skills**")
            skill_chips(jd.preferred_skills[:8], "gray")

    with jd_col2:
        if jd.responsibilities:
            st.markdown("**Key Responsibilities**")
            for resp in jd.responsibilities[:6]:
                st.markdown(f"→ {resp}")

        if jd.ats_keywords:
            st.markdown("**ATS Keywords Detected**")
            skill_chips(jd.ats_keywords[:15], "default")

    # ── MATCH DETAILS ────────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)

    mc1, mc2 = st.columns(2)
    with mc1:
        section_header("", "Matched Requirements")
        if match.matched_requirements:
            for req in match.matched_requirements:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #f1f5f9;">
                    <span style="color:#10b981;font-weight:700;">✓</span>
                    <span style="color:#0f172a;font-size:0.9rem;">{req}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            empty_state("😔", "No direct matches found", "Consider developing the required skills.")

    with mc2:
        section_header("", "Missing Requirements")
        if match.missing_requirements:
            for req in match.missing_requirements:
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #f1f5f9;">
                    <span style="color:#ef4444;font-weight:700;">✗</span>
                    <span style="color:#0f172a;font-size:0.9rem;">{req}</span>
                </div>
                """, unsafe_allow_html=True)

    # ── ALIGNMENT ───────────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("Alignment Details", "Experience & Qualification Fit")

    a1, a2 = st.columns(2)
    with a1:
        st.markdown(f"""
        <div class="cl-card">
            <div style="font-weight:700;color:#0f172a;margin-bottom:6px;">Experience Alignment</div>
            <div style="color:#374151;font-size:0.9rem;">{match.experience_alignment}</div>
        </div>
        """, unsafe_allow_html=True)

    with a2:
        st.markdown(f"""
        <div class="cl-card">
            <div style="font-weight:700;color:#0f172a;margin-bottom:6px;">Qualification Alignment</div>
            <div style="color:#374151;font-size:0.9rem;">{match.qualification_alignment}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── MISSING ATS KEYWORDS ─────────────────────────────
    if match.missing_ats_keywords:
        st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
        section_header("ATS Optimization", "Missing ATS Keywords", "Consider adding these if you genuinely have these skills.")
        skill_chips(match.missing_ats_keywords, "orange")

    # ── RECOMMENDATIONS ──────────────────────────────────
    if match.recommendations:
        st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
        section_header("Recommendations", "How to Improve Your Match Score")
        for i, rec in enumerate(match.recommendations, 1):
            st.markdown(f"""
            <div class="cl-card cl-card-accent">
                <div style="display:flex;gap:12px;align-items:flex-start;">
                    <div style="background:#4f46e5;color:white;border-radius:50%;width:24px;height:24px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:0.8rem;flex-shrink:0;">{i}</div>
                    <div style="color:#374151;font-size:0.9rem;">{rec}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── VERIFICATION ─────────────────────────────────────
    if state.verification:
        st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
        section_header("Verification", "Quality Check")
        verification_status(state.verification)

    # ── AGENT ACTIVITY ───────────────────────────────────
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    with st.expander("Agent Activity Log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
