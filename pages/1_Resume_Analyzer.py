"""
CareerLens AI — Resume Analyzer Page
Free: 2 successful analyses
Pro: Unlimited analyses
"""

import streamlit as st
import sys
import os
from html import escape

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Resume Analyzer | CareerLens AI",
    page_icon=":material/description:",
    layout="wide",
)

from pypdf import PdfReader
import plotly.express as px
import pandas as pd

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    skill_chips,
    score_display,
    agent_activity_panel,
    empty_state,
    notice,
    pill,
    rich_text,
    style_chart,
    CHART,
    card_grid,
)

from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

from core.auth_service import (
    get_feature_status,
    increment_feature_usage,
)


# ============================================================
# RENDER HELPERS (presentation only)
# ============================================================

def _skill_card(skill_data, tone):
    """One skill as a match card: name, category, demand pill and demand share."""

    category_html = (
        f'<div class="cl-match-meta">{escape(str(skill_data.category))}</div>'
        if skill_data.category
        else ""
    )

    return (
        '<div class="cl-match-card cl-wrap">'
        '<div class="cl-row">'
        "<div>"
        f'<div class="cl-match-skill">{escape(str(skill_data.skill))}</div>'
        f"{category_html}"
        "</div>"
        f'{pill(f"{skill_data.demand_level} demand", tone)}'
        "</div>"
        '<div class="cl-match-meta">Market demand: '
        f"<strong>{escape(str(skill_data.demand_percentage))}%</strong></div>"
        "</div>"
    )


def _card_rows(cards):
    """Two equal-height cards per row; one column on phones, so a ranked list
    keeps its order."""

    st.html(card_grid(cards, cols=2))


# ============================================================
# PAGE SETUP
# ============================================================

inject_css()
sidebar_branding()

page_header(
    "Resume Analyzer",
    "Upload your resume and pick a target role. CareerLens parses your profile with NLP, "
    "calculates a weighted market fit score from its skills dataset and lists "
    "your priority skill gaps.",
)


# ============================================================
# USER ACCESS
# ============================================================

current_user = st.session_state.get("user")

is_logged_in = st.session_state.get(
    "authenticated",
    False,
)

resume_access = None


# ============================================================
# CHECK FREE / PRO ACCESS
# ============================================================

if is_logged_in and current_user:

    resume_access = get_feature_status(
        current_user["id"],
        "resume_analyzer",
    )

    # --------------------------------------------------------
    # PRO USER
    # --------------------------------------------------------

    if resume_access["plan"] == "Pro":

        st.html(
            f'<div class="cl-text">{pill("CareerLens Pro")} '
            "Unlimited resume analysis</div>"
        )

    # --------------------------------------------------------
    # FREE USER WITH CREDITS
    # --------------------------------------------------------

    elif resume_access["allowed"]:

        st.html(
            f'<div class="cl-text">{pill("CareerLens Free", "gray")} '
            f"{escape(str(resume_access['remaining']))} of "
            f"{escape(str(resume_access['limit']))} resume analyses remaining.</div>"
        )

    # --------------------------------------------------------
    # FREE LIMIT REACHED
    # --------------------------------------------------------

    else:

        notice(
            "Free resume analysis limit reached",
            "You've used your 2 free resume analyses. "
            "Upgrade to <strong>CareerLens Pro</strong> to continue analysing resumes "
            "without the Free-plan limit and unlock the complete CareerLens "
            "career-preparation toolkit.",
            tone="warning",
        )

        with st.container(horizontal=True):

            if st.button(
                "Upgrade to CareerLens Pro",
                type="primary",
                key="resume_upgrade_to_pro",
            ):

                st.switch_page(
                    "pages/9_Plans.py"
                )

            if st.button(
                "Back to dashboard",
                key="resume_back_dashboard",
            ):

                st.switch_page(
                    "pages/0_Dashboard.py"
                )

        st.stop()


# ============================================================
# INPUT SECTION
# ============================================================

section_header(
    "",
    "Set your target",
    "Choose your role and upload your resume.",
)

col_role, col_upload = st.columns(
    [1, 2]
)


with col_role:

    target_role = st.selectbox(
        "Target Role",
        SUPPORTED_ROLES,
        help=(
            "Select the role you're targeting "
            "for market fit analysis."
        ),
    )


with col_upload:

    uploaded_file = st.file_uploader(
        "Upload Resume (PDF)",
        type=["pdf"],
        help="Upload your resume as a PDF file.",
    )


# ============================================================
# CREDIT STATUS
# ============================================================

if is_logged_in and current_user:

    resume_access = get_feature_status(
        current_user["id"],
        "resume_analyzer",
    )

    if resume_access["plan"] == "Free":

        st.html(
            '<div class="cl-small cl-muted">'
            "A credit is used only after an analysis completes successfully."
            "</div>"
        )


# ============================================================
# ANALYZE BUTTON
# ============================================================

analyze_btn = st.button(
    "Analyse my resume",
    type="primary",
    key="analyze_resume_button",
)


# ============================================================
# RUN ANALYSIS
# ============================================================

if analyze_btn:

    # --------------------------------------------------------
    # RECHECK LIMIT BEFORE RUNNING
    # --------------------------------------------------------

    if is_logged_in and current_user:

        latest_access = get_feature_status(
            current_user["id"],
            "resume_analyzer",
        )

        if not latest_access["allowed"]:

            st.error(
                "Your free resume analysis limit has been reached."
            )

            if st.button(
                "View CareerLens plans",
                type="primary",
                key="analysis_limit_plans",
            ):

                st.switch_page(
                    "pages/9_Plans.py"
                )

            st.stop()


    # --------------------------------------------------------
    # PDF REQUIRED
    # --------------------------------------------------------

    if uploaded_file is None:

        st.warning(
            "Please upload your resume PDF first."
        )

    else:

        # ----------------------------------------------------
        # READ PDF
        # ----------------------------------------------------

        try:

            reader = PdfReader(
                uploaded_file
            )

            resume_text = ""

            for page in reader.pages:

                text = page.extract_text()

                if text:
                    resume_text += text + "\n"

        except Exception as e:

            st.error(
                f"Could not read PDF: {str(e)[:120]}"
            )

            st.stop()


        # ----------------------------------------------------
        # VALIDATE TEXT
        # ----------------------------------------------------

        if not resume_text.strip():

            st.warning(
                "Could not extract text from the PDF. "
                "It may be a scanned image. "
                "Please try a text-based PDF."
            )

            st.stop()


        # ----------------------------------------------------
        # RUN AGENT WORKFLOW
        # ----------------------------------------------------

        with st.spinner(
            "Running the Resume Intelligence and "
            "Market Intelligence agents..."
        ):

            state = run_agent_workflow(
                intent="analyze_resume",
                target_role=target_role,
                resume_text=resume_text,
            )


        # ----------------------------------------------------
        # SAVE STATE
        # ----------------------------------------------------

        st.session_state[
            "cl_state"
        ] = state.model_dump()

        st.session_state[
            "agent_executions"
        ] = [
            execution.model_dump()
            for execution in state.agent_executions
        ]

        st.session_state[
            "resume_text"
        ] = resume_text

        st.session_state[
            "target_role"
        ] = target_role


        # ----------------------------------------------------
        # CHECK SUCCESS
        # ----------------------------------------------------

        analysis_successful = (
            not state.error
            and state.candidate_profile is not None
            and state.market_fit is not None
        )


        # ----------------------------------------------------
        # CONSUME CREDIT ONLY ON SUCCESS
        # ----------------------------------------------------

        if (
            analysis_successful
            and is_logged_in
            and current_user
        ):

            increment_feature_usage(
                current_user["id"],
                "resume_analyzer",
            )


        # ----------------------------------------------------
        # RESULT MESSAGE
        # ----------------------------------------------------

        if analysis_successful:

            st.success(
                "Analysis complete."
            )

            if is_logged_in and current_user:

                updated_access = get_feature_status(
                    current_user["id"],
                    "resume_analyzer",
                )

                if updated_access["plan"] == "Free":

                    st.info(
                        f"Free resume analyses remaining: "
                        f"{updated_access['remaining']} of "
                        f"{updated_access['limit']}"
                    )

        else:

            if state.error:

                st.error(
                    f"Analysis error: {state.error}"
                )

            else:

                st.error(
                    "Analysis could not be completed. "
                    "Your free credit was not used."
                )


# ============================================================
# DISPLAY RESULTS
# ============================================================

if "cl_state" in st.session_state:

    from core.models import CareerLensState

    state_data = st.session_state[
        "cl_state"
    ]

    state = CareerLensState(
        **state_data
    )


    # --------------------------------------------------------
    # ERROR
    # --------------------------------------------------------

    if state.error:

        st.error(
            f"Analysis error: {state.error}"
        )

        st.stop()


    profile = state.candidate_profile
    market_fit = state.market_fit


    if profile is None or market_fit is None:

        empty_state(
            "file-text",
            "No analysis yet",
            "Upload a resume and select Analyse my resume.",
        )

        st.stop()


    st.html(
        '<hr class="cl-divider">'
    )


    # ========================================================
    # CANDIDATE PROFILE
    # ========================================================

    section_header(
        "",
        "Your profile",
        (
            "Extracted from your resume by the "
            "Resume Intelligence Agent using NLP."
        ),
    )


    p_col1, p_col2 = st.columns(
        [1, 2]
    )


    # --------------------------------------------------------
    # PROFILE DETAILS
    # --------------------------------------------------------

    with p_col1:

        contact_lines = ""

        if profile.email:

            contact_lines += (
                f'<div class="cl-small cl-muted">{escape(str(profile.email))}</div>'
            )

        if profile.phone:

            contact_lines += (
                f'<div class="cl-small cl-muted">{escape(str(profile.phone))}</div>'
            )

        if profile.location:

            contact_lines += (
                f'<div class="cl-small cl-muted">{escape(str(profile.location))}</div>'
            )

        profile_rows = (
            "<tr><td>Experience</td>"
            f"<td>{escape(str(profile.years_of_experience))} years</td></tr>"
        )

        if profile.is_student:

            profile_type = "Student / early career"

        else:

            profile_type = "Professional"

        profile_rows += (
            f"<tr><td>Profile type</td><td>{profile_type}</td></tr>"
        )

        st.html(
            '<div class="cl-card cl-stack">'
            '<div class="cl-wrap">'
            '<div class="cl-card-title">'
            f"{escape(str(profile.name or 'Name not detected'))}"
            "</div>"
            f"{contact_lines}"
            "</div>"
            f'<table class="cl-kv">{profile_rows}</table>'
            "</div>"
        )


    # --------------------------------------------------------
    # SUMMARY + STATS
    # --------------------------------------------------------

    with p_col2:

        if profile.summary:

            st.html(
                '<div class="cl-card cl-wrap">'
                '<div class="cl-card-title">Professional summary</div>'
                f"{rich_text(profile.summary)}"
                "</div>"
            )


        s1, s2, s3, s4 = st.columns(
            4
        )

        s1.metric(
            "Skills detected",
            len(profile.all_skills),
        )

        s2.metric(
            "Experience entries",
            len(profile.experience),
        )

        s3.metric(
            "Projects",
            len(profile.projects),
        )

        s4.metric(
            "Certifications",
            len(profile.certifications),
        )


    # ========================================================
    # MARKET FIT
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        f"Career fit for {escape(str(target_role))}",
        (
            "Calculated deterministically from the "
            "CareerLens skills dataset, not an "
            "AI-generated number."
        ),
    )


    # The score card carries the fit score at one decimal, so the
    # stat row below lists only the counts.
    score_display(
        score=market_fit.fit_score,
        tier=market_fit.recommendation_tier,
        description=market_fit.summary_explanation,
        decimals=1,
    )


    m1, m2, m3 = st.columns(
        3
    )

    m1.metric(
        "Matched skills",
        market_fit.matched_count,
    )

    m2.metric(
        "Skill gaps",
        market_fit.missing_count,
    )

    m3.metric(
        "Total role skills",
        market_fit.total_role_skills,
    )


    # ========================================================
    # MARKET ALIGNMENT
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        "Market alignment",
        (
            "Top skills ranked by market demand, "
            "coloured by your match status."
        ),
    )


    chart_rows = []


    for skill_data in market_fit.matched_skills[:8]:

        chart_rows.append(
            {
                "Skill": skill_data.skill,
                "Demand %":
                    skill_data.demand_percentage,
                "Status":
                    "✓ Matched",
                "Level":
                    skill_data.demand_level,
            }
        )


    for skill_data in market_fit.missing_skills[:8]:

        chart_rows.append(
            {
                "Skill":
                    skill_data.skill,
                "Demand %":
                    skill_data.demand_percentage,
                "Status":
                    "✗ Skill Gap",
                "Level":
                    skill_data.demand_level,
            }
        )


    if chart_rows:

        chart_df = pd.DataFrame(
            chart_rows
        ).sort_values(
            "Demand %",
            ascending=True,
        )


        fig = px.bar(
            chart_df,
            x="Demand %",
            y="Skill",
            color="Status",
            orientation="h",
            color_discrete_map={
                "✓ Matched":
                    CHART["green"],
                "✗ Skill Gap":
                    CHART["red"],
            },
            height=max(
                400,
                len(chart_rows) * 30,
            ),
        )


        fig.update_layout(
            legend_title_text="",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
            ),
            yaxis=dict(
                autorange=True,
                title=None,
            ),
            xaxis=dict(
                title=
                    "Market demand (%)",
            ),
        )


        fig.update_traces(
            marker_line_width=0
        )


        # Display names only: the Status values and colour keys above
        # stay as they are; the legend and tooltip drop the glyphs.
        legend_labels = {
            "✓ Matched": "Matched",
            "✗ Skill Gap": "Skill gap",
        }

        fig.for_each_trace(
            lambda trace: trace.update(
                name=legend_labels.get(trace.name, trace.name),
                hovertemplate=(
                    "%{y}<br>Market demand: %{x}%<extra>"
                    + legend_labels.get(trace.name, trace.name)
                    + "</extra>"
                ),
            )
        )


        style_chart(fig)


        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    else:

        empty_state(
            "bar-chart",
            "No skills to chart",
            "Matched and missing skills for this role appear here, "
            "ranked by market demand.",
        )


    # ========================================================
    # SKILLS INVENTORY
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        "Skills detected in your resume",
    )


    if profile.all_skills:

        t1, t2, t3 = st.columns(
            3
        )


        with t1:

            st.markdown(
                "**Technical skills**"
            )

            skill_chips(
                (
                    profile.technical_skills[:10]
                    if profile.technical_skills
                    else profile.all_skills[:8]
                ),
                "default",
            )


        with t2:

            st.markdown(
                "**Business skills**"
            )

            if profile.business_skills:

                skill_chips(
                    profile.business_skills[:8],
                    "green",
                )

            else:

                st.caption(
                    "None detected"
                )


        with t3:

            st.markdown(
                "**Soft skills**"
            )

            if profile.soft_skills:

                skill_chips(
                    profile.soft_skills[:8],
                    "gray",
                )

            else:

                st.caption(
                    "None detected"
                )


    else:

        empty_state(
            "search",
            "No skills detected",
            (
                "Try using a text-based PDF "
                "with clearly listed skills."
            ),
        )


    # ========================================================
    # MATCHED SKILLS
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        "Your strengths for this role",
        (
            "Skills in your resume "
            "with high market demand."
        ),
    )


    if market_fit.matched_skills:

        _card_rows(
            [
                _skill_card(skill_data, "green")
                for skill_data in market_fit.matched_skills[:8]
            ]
        )

    else:

        empty_state(
            "search",
            "No matched skills",
            "None of this role's skills were found in your resume.",
        )


    # ========================================================
    # PRIORITY GAPS
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        "Top gaps to close",
        (
            "Missing skills ranked by "
            "market demand impact."
        ),
    )


    if market_fit.priority_gaps:

        _card_rows(
            [
                _skill_card(
                    gap,
                    {
                        "high": "red",
                        "medium": "amber",
                    }.get(str(gap.demand_level).lower(), "gray"),
                )
                for gap in market_fit.priority_gaps
            ]
        )

    else:

        empty_state(
            "check-circle",
            "No priority gaps",
            "No missing skills were ranked as priority gaps for this role.",
        )


    # ========================================================
    # ALL MISSING SKILLS
    # ========================================================

    with st.expander(
        f"View all {market_fit.missing_count} missing skills"
    ):

        missing_df = pd.DataFrame(
            [
                {
                    "Skill":
                        skill.skill,
                    "Category":
                        skill.category,
                    "Market Demand %":
                        skill.demand_percentage,
                    "Demand Level":
                        skill.demand_level,
                }

                for skill
                in market_fit.missing_skills
            ]
        )


        st.dataframe(
            missing_df,
            hide_index=True,
            use_container_width=True,
        )


    # ========================================================
    # AGENT ACTIVITY
    # ========================================================

    st.html(
        '<hr class="cl-divider">'
    )


    section_header(
        "",
        "Agent activity",
    )


    with st.expander(
        "View Agent Activity",
        expanded=True,
    ):

        agent_activity_panel(
            st.session_state.get(
                "agent_executions",
                [],
            )
        )