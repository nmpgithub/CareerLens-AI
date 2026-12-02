"""
CareerLens AI — JD Match Page
Compare resume against job description with transparent scoring.
"""
import streamlit as st
import sys, os
from html import escape
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="JD Match | CareerLens AI",
    page_icon=":material/target:",
    layout="wide",
)

import plotly.graph_objects as go
from pypdf import PdfReader

from core.ui_components import (
    inject_css, sidebar_branding, page_header, section_header,
    skill_chips, agent_activity_panel, empty_state,
    verification_status, notice, pill, icon, check_list, rich_text,
)
from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

page_header(
    "JD Match",
    "Paste a job description to get a transparent, weighted match score. CareerLens pulls out "
    "the required skills, qualifications and ATS keywords and compares them with your resume, "
    "with the full score breakdown.",
)

# ─────────────────────────────────────────────
# INPUTS
# ─────────────────────────────────────────────
section_header("", "Your resume", "Use the resume you analyzed earlier or upload a PDF.")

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
    notice(
        "Using your resume from Resume Analyzer",
        "Choose <strong>Upload new resume</strong> to use a different one.",
        tone="info",
    )

section_header("", "Job description", "Pick the role, then paste the full job description.")
target_role = st.selectbox("Target role", SUPPORTED_ROLES, key="jd_role")
jd_text = st.text_area(
    "Paste the full job description here",
    height=250,
    placeholder="Paste the job description text here...\n\nInclude responsibilities, requirements, and qualifications for best results.",
)

analyze_jd = st.button("Analyze JD match", type="primary")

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
        st.success("JD analysis complete.")

# ─────────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────────
if "cl_state" in st.session_state:
    from core.models import CareerLensState
    state = CareerLensState(**st.session_state["cl_state"])

    if state.jd_match is None or state.jd_analysis is None:
        empty_state("target", "No JD analysis yet", "Paste a job description above and select Analyze JD match.")
        st.stop()

    jd = state.jd_analysis
    match = state.jd_match

    st.html('<hr class="cl-divider">')

    # ── MATCH SCORE ─────────────────────────────────────
    section_header(
        "",
        "JD match score",
        "Transparent weighted scoring: 60% required skills, 20% preferred skills, "
        "10% experience and 10% qualifications.",
    )

    tier = "Strong Match" if match.match_score >= 70 else "Moderate Match" if match.match_score >= 50 else "Low Match"
    # Same markup as score_display(), but the explanation is a multi-line
    # breakdown ("•" lines), so it goes through rich_text() to keep its lines.
    tier_tone = {"Strong Match": "green", "Moderate Match": "amber"}.get(tier, "red")
    meter_pct = max(0.0, min(100.0, float(match.match_score)))
    st.html(
        '<div class="cl-score">'
        '<div class="cl-score-figure">'
        f'<span class="cl-score-value">{match.match_score:.1f}%</span>'
        '<span class="cl-score-caption">JD match</span>'
        '</div>'
        '<div class="cl-score-body">'
        f'{pill(tier, tier_tone)}'
        f'<div class="cl-score-desc cl-wrap">{rich_text(match.score_explanation)}</div>'
        f'<div class="cl-meter cl-meter-{tier_tone}" role="meter" aria-valuemin="0" '
        f'aria-valuemax="100" aria-valuenow="{meter_pct:.0f}" aria-label="JD match score">'
        f'<i style="width:{meter_pct:.0f}%"></i></div>'
        '</div>'
        '</div>'
    )

    # Score breakdown
    stat_cols = st.columns(3)
    stats = [
        (len(match.matched_requirements), "Requirements matched"),
        (len(match.missing_requirements), "Requirements missing"),
        (len(match.missing_ats_keywords), "ATS keywords missing"),
    ]
    for col, (value, label) in zip(stat_cols, stats):
        with col:
            st.html(
                '<div class="cl-stat">'
                f'<div class="cl-stat-value">{value}</div>'
                f'<div class="cl-stat-label">{label}</div>'
                '</div>'
            )

    # ── JD EXTRACTED ────────────────────────────────────
    st.html('<hr class="cl-divider">')
    section_header("", "What we extracted from the job description")

    jd_col1, jd_col2 = st.columns(2)

    with jd_col1:
        experience_required = ', '.join(jd.experience_requirements) or "Not specified"
        st.html(
            '<div class="cl-card">'
            '<div class="cl-card-title">Job details</div>'
            '<table class="cl-kv">'
            f'<tr><td>Role</td><td class="cl-wrap">{escape(str(jd.role_title or "Not specified"))}</td></tr>'
            f'<tr><td>Seniority</td><td class="cl-wrap">{escape(str(jd.seniority_level))}</td></tr>'
            f'<tr><td>Experience required</td><td class="cl-wrap">{escape(str(experience_required))}</td></tr>'
            '</table>'
            '</div>'
        )

        if jd.required_skills:
            st.markdown("**Required skills**")
            skill_chips(jd.required_skills[:12], "default")

        if jd.preferred_skills:
            st.markdown("**Preferred skills**")
            skill_chips(jd.preferred_skills[:8], "gray")

    with jd_col2:
        if jd.responsibilities:
            st.markdown("**Key responsibilities**")
            resp_rows = "".join(
                f'<li>{icon("arrow-right", 18)}<div class="cl-wrap">{rich_text(resp)}</div></li>'
                for resp in jd.responsibilities[:6]
            )
            st.html(f'<ul class="cl-list">{resp_rows}</ul>')

        if jd.ats_keywords:
            st.markdown("**ATS keywords detected**")
            keyword_tags = "".join(
                f'<span class="cl-tag">{escape(str(kw))}</span>' for kw in jd.ats_keywords[:15]
            )
            st.html(f'<div class="cl-tags">{keyword_tags}</div>')

    # ── MATCH DETAILS ────────────────────────────────────
    st.html('<hr class="cl-divider">')

    mc1, mc2 = st.columns(2)
    with mc1:
        section_header("", "Matched requirements")
        if match.matched_requirements:
            st.html(check_list(match.matched_requirements, "check"))
        else:
            empty_state("search", "No direct matches found", "Consider developing the required skills.")

    with mc2:
        section_header("", "Missing requirements")
        if match.missing_requirements:
            st.html(check_list(match.missing_requirements, "x"))
        else:
            empty_state(
                "check-circle",
                "No missing requirements identified",
                "CareerLens found no requirement in this job description "
                "that is absent from your resume.",
            )

    # ── ALIGNMENT ───────────────────────────────────────
    st.html('<hr class="cl-divider">')
    section_header("", "Experience and qualification fit")

    a1, a2 = st.columns(2)
    with a1:
        st.html(
            '<div class="cl-card">'
            '<div class="cl-card-title">Experience alignment</div>'
            f'<div class="cl-card-body cl-wrap">{rich_text(match.experience_alignment)}</div>'
            '</div>'
        )

    with a2:
        st.html(
            '<div class="cl-card">'
            '<div class="cl-card-title">Qualification alignment</div>'
            f'<div class="cl-card-body cl-wrap">{rich_text(match.qualification_alignment)}</div>'
            '</div>'
        )

    # ── MISSING ATS KEYWORDS ─────────────────────────────
    if match.missing_ats_keywords:
        st.html('<hr class="cl-divider">')
        section_header("", "Missing ATS keywords", "Consider adding these if you genuinely have these skills.")
        skill_chips(match.missing_ats_keywords, "orange")

    # ── RECOMMENDATIONS ──────────────────────────────────
    if match.recommendations:
        st.html('<hr class="cl-divider">')
        section_header("", "How to improve your match score")
        rec_rows = []
        for i, rec in enumerate(match.recommendations, 1):
            rec_rows.append(
                f'<li><span class="cl-num">{i}</span><div class="cl-wrap">{rich_text(rec)}</div></li>'
            )
        st.html(f'<ol class="cl-list cl-measure">{"".join(rec_rows)}</ol>')

    # ── VERIFICATION ─────────────────────────────────────
    if state.verification:
        st.html('<hr class="cl-divider">')
        section_header("", "Quality check")
        verification_status(state.verification)

    # ── AGENT ACTIVITY ───────────────────────────────────
    st.html('<hr class="cl-divider">')
    with st.expander("Agent activity log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
