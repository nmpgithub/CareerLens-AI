"""
CareerLens AI — Interview Coach Page
Personalized interview preparation.
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="Interview Coach | CareerLens AI",
    page_icon="🎙️",
    layout="wide",
)

from core.ui_components import (
    inject_css, sidebar_branding, hero_banner, section_header,
    agent_activity_panel, empty_state,
)
from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

inject_css()
sidebar_branding()

hero_banner(
    badge="Interview Coach",
    title="Prepare with questions",
    title_highlight="built from your profile.",
    subtitle=(
        "CareerLens generates personalized interview questions based on your actual resume, "
        "skills, projects, and identified weaknesses — not generic question banks. "
        "Includes HR, technical, behavioral, project, and scenario questions."
    ),
)

# ─────────────────────────────────────────────
# GENERATE QUESTIONS
# ─────────────────────────────────────────────
section_header("Interview Prep", "Generate Personalized Questions", "")

has_state = "cl_state" in st.session_state
if not has_state:
    st.markdown("""
    <div class="cl-card cl-card-warning">
        <strong>⚠️ Resume analysis required</strong><br>
        Go to <strong>Resume Analyzer</strong> first to upload your resume.
        Your profile will be used to generate personalized questions.
    </div>
    """, unsafe_allow_html=True)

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

_, gen_col, _ = st.columns([2, 1, 2])
with gen_col:
    gen_questions = st.button("🎙️ Generate Interview Questions", type="primary", use_container_width=True)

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
        empty_state("🎙️", "No interview prep yet", "Click 'Generate Interview Questions' above.")
        st.stop()

    prep = state.interview_prep

    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)

    # Strategy
    if prep.preparation_strategy:
        st.markdown(f"""
        <div class="cl-card cl-card-accent">
            <div style="font-size:0.72rem;color:#6366f1;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:6px;">Preparation Strategy</div>
            <div style="color:#374151;font-size:0.95rem;line-height:1.7;">{prep.preparation_strategy}</div>
        </div>
        """, unsafe_allow_html=True)

    # Focus areas
    if prep.focus_areas:
        from core.ui_components import skill_chips
        st.markdown("**Focus Areas for This Interview:**")
        skill_chips(prep.focus_areas[:8], "default")

    # Category stats
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("", "Questions by Category", "")

    from collections import Counter
    cat_counts = Counter(q.category for q in prep.questions)

    cat_cols = st.columns(len(cat_counts))
    cat_colors = {
        "HR": "#dbeafe",
        "Technical": "#fce7f3",
        "Behavioral": "#d1fae5",
        "Project": "#e0e7ff",
        "Scenario": "#fef3c7",
        "Weak-Area": "#fee2e2",
        "General": "#f3f4f6",
    }
    for i, (cat, count) in enumerate(cat_counts.items()):
        with cat_cols[i % len(cat_cols)]:
            color = cat_colors.get(cat, "#f3f4f6")
            st.markdown(f"""
            <div style="background:{color};border-radius:12px;padding:0.75rem 1rem;text-align:center;margin-bottom:0.5rem;">
                <div style="font-weight:800;font-size:1.3rem;color:#0f172a;">{count}</div>
                <div style="font-size:0.8rem;color:#374151;font-weight:600;">{cat}</div>
            </div>
            """, unsafe_allow_html=True)

    # Questions by category tabs
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    section_header("Questions", "Your Personalized Interview Questions", "")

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
                    f'<span style="display:inline-block;margin:2px;padding:1px 8px;background:#f1f5f9;border-radius:999px;font-size:0.68rem;color:#64748b;">{tag}</span>'
                    for tag in q.tags
                )
                st.markdown(f"""
                <div class="cl-question-card">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
                        <span class="cl-question-category {cat_css}">{cat}</span>
                        <span style="color:#94a3b8;font-size:0.75rem;">Q{i}</span>
                    </div>
                    <div style="font-weight:600;color:#0f172a;font-size:0.95rem;margin-bottom:8px;">{q.question}</div>
                    {('<div style="margin-top:8px;padding:8px 12px;background:#f8fafc;border-radius:8px;border-left:3px solid #c7d2fe;font-size:0.84rem;color:#374151;"><strong style=\'color:#4f46e5;\'>Answer Framework:</strong> ' + q.answer_framework + '</div>') if q.answer_framework else ''}
                    <div style="margin-top:8px;">{tags_html}</div>
                </div>
                """, unsafe_allow_html=True)

    # Agent Activity
    st.markdown('<hr class="cl-divider">', unsafe_allow_html=True)
    with st.expander("Agent Activity Log", expanded=False):
        agent_activity_panel(st.session_state.get("agent_executions", []))
