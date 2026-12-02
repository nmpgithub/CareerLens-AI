"""
CareerLens AI — Interview Coach Page
Personalized interview preparation.
"""
import streamlit as st
import sys, os
from html import escape
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="Interview Coach | CareerLens AI",
    page_icon=":material/mic:",
    layout="wide",
)

from core.ui_components import (
    inject_css, sidebar_branding, page_header, section_header,
    agent_activity_panel, empty_state, notice,
)
from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

page_header(
    "Interview Coach",
    "Interview questions written from your resume, skills, projects and weak areas, "
    "not a generic question bank. Covers HR, technical, behavioral, project and scenario questions.",
)

# ─────────────────────────────────────────────
# GENERATE QUESTIONS
# ─────────────────────────────────────────────
section_header("", "Generate your questions", "")

has_state = "cl_state" in st.session_state
if not has_state:
    notice(
        "Resume analysis required",
        "Go to <strong>Resume Analyzer</strong> first to upload your resume. "
        "Your profile is used to write the questions.",
        tone="warning",
    )

target_role = st.selectbox(
    "Target Role",
    SUPPORTED_ROLES,
    index=SUPPORTED_ROLES.index(st.session_state.get("target_role", SUPPORTED_ROLES[0]))
    if st.session_state.get("target_role") in SUPPORTED_ROLES else 0,
    key="interview_role",
)

# Optional JD for more targeted questions
with st.expander("Optional: Add Job Description for More Targeted Questions"):
    jd_text = st.text_area(
        "Paste job description (optional)",
        height=120,
        key="interview_jd",
        value=st.session_state.get("jd_text", ""),
    )

gen_questions = st.button("Generate interview questions", type="primary")

if gen_questions:
    if not has_state:
        st.warning("Please analyze your resume first in the Resume Analyzer.")
    else:
        with st.spinner("Interview Coach Agent generating personalized questions..."):
            existing_state = None
            if has_state:
                from core.models import CareerLensState
                try:
                    existing_state = CareerLensState(**st.session_state["cl_state"])
                except Exception:
                    pass

            state = run_agent_workflow(
                intent="prepare_interview",
                target_role=target_role,
                resume_text=st.session_state.get("resume_text", ""),
                jd_text=jd_text if jd_text else "",
                existing_state=existing_state,
            )

        st.session_state["cl_state"] = state.model_dump()
        st.session_state["agent_executions"] = [e.model_dump() for e in state.agent_executions]

        if state.error:
            st.error(f"Error: {state.error}")
        else:
            st.success(f"Generated {len(state.interview_prep.questions) if state.interview_prep else 0} personalized questions!")

# ─────────────────────────────────────────────
# DISPLAY QUESTIONS
# ─────────────────────────────────────────────
if "cl_state" in st.session_state:
    from core.models import CareerLensState
    state = CareerLensState(**st.session_state["cl_state"])

    if state.interview_prep is None:
        empty_state("mic", "No interview prep yet", "Select Generate interview questions above.")
        st.stop()

    prep = state.interview_prep

    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)

    # Strategy
    if prep.preparation_strategy:
        st.html(
            '<div class="cl-card cl-card-accent">'
            '<div class="cl-card-title">Preparation strategy</div>'
            f'<div class="cl-card-body">{escape(str(prep.preparation_strategy))}</div>'
            '</div>'
        )

    # Focus areas
    if prep.focus_areas:
        from core.ui_components import skill_chips
        st.markdown("**Focus areas for this interview**")
        skill_chips(prep.focus_areas[:8], "default")

    # Category stats
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("", "Questions by category", "")

    from collections import Counter
    cat_counts = Counter(q.category for q in prep.questions)

    cat_cols = st.columns(len(cat_counts))
    for i, (cat, count) in enumerate(cat_counts.items()):
        with cat_cols[i % len(cat_cols)]:
            st.html(
                '<div class="cl-stat">'
                f'<div class="cl-stat-value">{count}</div>'
                f'<div class="cl-stat-label">{escape(str(cat))}</div>'
                '</div>'
            )

    # Questions by category tabs
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("", "Your interview questions", "")

    # Group questions by category
    categories = list(dict.fromkeys(q.category for q in prep.questions))
    tabs = st.tabs([f"{cat} ({cat_counts[cat]})" for cat in categories])

    cat_css_map = {
        "HR": "cl-cat-hr",
        "Technical": "cl-cat-technical",
        "Behavioral": "cl-cat-behavioral",
        "Project": "cl-cat-project",
        "Scenario": "cl-cat-scenario",
        "Weak-Area": "cl-cat-weak-area",
        "General": "cl-cat-general",
    }

    for tab, cat in zip(tabs, categories):
        with tab:
            cat_questions = [q for q in prep.questions if q.category == cat]
            for i, q in enumerate(cat_questions, 1):
                cat_css = cat_css_map.get(cat, "cl-cat-general")
                tags_html = "".join(
                    f'<span class="cl-tag">{escape(str(tag))}</span>' for tag in q.tags
                )
                framework_html = (
                    '<div class="cl-note"><strong>Answer framework:</strong> '
                    f'{escape(str(q.answer_framework))}</div>'
                    if q.answer_framework else ""
                )
                tags_row = f'<div class="cl-tags">{tags_html}</div>' if tags_html else ""
                st.html(
                    '<div class="cl-question-card">'
                    '<div class="cl-row">'
                    f'<span class="cl-question-category {cat_css}">{escape(str(cat))}</span>'
                    f'<span class="cl-q-num">Q{i}</span>'
                    '</div>'
                    f'<div class="cl-q-text">{escape(str(q.question))}</div>'
                    f'{framework_html}{tags_row}'
                    '</div>'
                )

    # Agent Activity
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    with st.expander("Agent activity log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
