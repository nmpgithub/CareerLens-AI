"""
CareerLens AI — Resume Analyzer Page
Free: 2 successful analyses
Pro: Unlimited analyses
"""

import streamlit as st
import sys
import os

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Resume Analyzer | CareerLens AI",
    page_icon="📄",
    layout="wide",
)

from pypdf import PdfReader
import plotly.express as px
import pandas as pd

from core.ui_components import (
    inject_css,
    sidebar_branding,
    hero_banner,
    section_header,
    skill_chips,
    score_display,
    agent_activity_panel,
    empty_state,
)

from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES

from core.auth_service import (
    get_feature_status,
    increment_feature_usage,
)


# ============================================================
# PAGE SETUP
# ============================================================

inject_css()
sidebar_branding()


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

        st.success(
            "💎 CareerLens Pro — Unlimited Resume Analysis"
        )

    # --------------------------------------------------------
    # FREE USER WITH CREDITS
    # --------------------------------------------------------

    elif resume_access["allowed"]:

        st.info(
            f"🎁 CareerLens Free — "
            f"{resume_access['remaining']} of "
            f"{resume_access['limit']} resume analyses remaining."
        )

    # --------------------------------------------------------
    # FREE LIMIT REACHED
    # --------------------------------------------------------

    else:

        st.error(
            "🔒 Free Resume Analysis Limit Reached"
        )

        st.header(
            "You've used your 2 free Resume Analyses."
        )

        st.write(
            """
You've already experienced CareerLens Resume Intelligence.

Upgrade to **CareerLens Pro** to continue analyzing resumes
without the Free-plan limit and unlock the complete CareerLens
career-preparation toolkit.
"""
        )

        upgrade_col, dashboard_col = st.columns(
            2
        )

        with upgrade_col:

            if st.button(
                "💎 Upgrade to CareerLens Pro",
                type="primary",
                use_container_width=True,
                key="resume_upgrade_to_pro",
            ):

                st.switch_page(
                    "pages/9_Plans.py"
                )

        with dashboard_col:

            if st.button(
                "← Back to Dashboard",
                use_container_width=True,
                key="resume_back_dashboard",
            ):

                st.switch_page(
                    "pages/0_Dashboard.py"
                )

        st.stop()


# ============================================================
# HERO
# ============================================================

hero_banner(
    badge="Resume Analyzer",
    title="Upload. Analyze.",
    title_highlight="Discover your market fit.",
    subtitle=(
        "Upload your resume and select a target role. "
        "CareerLens AI will parse your profile using NLP, "
        "calculate your weighted market fit score from our skills dataset, "
        "and identify your priority skill gaps."
    ),
)


# ============================================================
# INPUT SECTION
# ============================================================

section_header(
    "Step 1",
    "Set Your Target",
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

        st.caption(
            f"🎁 Free Plan: "
            f"{resume_access['remaining']} of "
            f"{resume_access['limit']} successful Resume Analyses remaining. "
            "A credit is used only after an analysis completes successfully."
        )


# ============================================================
# ANALYZE BUTTON
# ============================================================

_, btn_col, _ = st.columns(
    [2, 1, 2]
)

with btn_col:

    analyze_btn = st.button(
        "🔍 Analyze My Career",
        type="primary",
        use_container_width=True,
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
                "🔒 Your free Resume Analysis limit has been reached."
            )

            if st.button(
                "💎 View CareerLens Plans",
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
            "Running Resume Intelligence Agent + "
            "Market Intelligence Agent..."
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
                "Analysis complete!"
            )

            if is_logged_in and current_user:

                updated_access = get_feature_status(
                    current_user["id"],
                    "resume_analyzer",
                )

                if updated_access["plan"] == "Free":

                    st.info(
                        f"🎁 Free Resume Analyses remaining: "
                        f"{updated_access['remaining']} / "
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
            "📄",
            "No analysis yet",
            "Upload a resume and click Analyze.",
        )

        st.stop()


    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    # ========================================================
    # CANDIDATE PROFILE
    # ========================================================

    section_header(
        "Candidate Profile",
        "Extracted from Your Resume",
        (
            "Parsed by the Resume Intelligence Agent "
            "using NLP."
        ),
    )


    p_col1, p_col2 = st.columns(
        [1, 2]
    )


    # --------------------------------------------------------
    # PROFILE DETAILS
    # --------------------------------------------------------

    with p_col1:

        with st.container(
            border=True
        ):

            st.markdown(
                f"### {profile.name or 'Name not detected'}"
            )

            if profile.email:

                st.write(
                    f"📧 {profile.email}"
                )

            if profile.phone:

                st.write(
                    f"📱 {profile.phone}"
                )

            if profile.location:

                st.write(
                    f"📍 {profile.location}"
                )

            st.divider()

            st.caption(
                "EXPERIENCE"
            )

            st.markdown(
                f"**{profile.years_of_experience} years**"
            )

            st.caption(
                "PROFILE TYPE"
            )

            if profile.is_student:

                st.markdown(
                    "**Student / Early Career**"
                )

            else:

                st.markdown(
                    "**Professional**"
                )


    # --------------------------------------------------------
    # SUMMARY + STATS
    # --------------------------------------------------------

    with p_col2:

        if profile.summary:

            with st.container(
                border=True
            ):

                st.caption(
                    "PROFESSIONAL SUMMARY"
                )

                st.write(
                    profile.summary
                )


        s1, s2, s3, s4 = st.columns(
            4
        )

        s1.metric(
            "Skills Detected",
            len(profile.all_skills),
        )

        s2.metric(
            "Experience Entries",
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

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Market Fit Analysis",
        f"{target_role} Career Fit Score",
        (
            "Calculated deterministically from the "
            "CareerLens skills dataset — not an "
            "AI-generated number."
        ),
    )


    score_display(
        score=market_fit.fit_score,
        tier=market_fit.recommendation_tier,
        description=market_fit.summary_explanation,
    )


    m1, m2, m3, m4 = st.columns(
        4
    )

    m1.metric(
        "Market Fit Score",
        f"{market_fit.fit_score:.1f}%",
    )

    m2.metric(
        "Matched Skills",
        market_fit.matched_count,
    )

    m3.metric(
        "Skill Gaps",
        market_fit.missing_count,
    )

    m4.metric(
        "Total Role Skills",
        market_fit.total_role_skills,
    )


    # ========================================================
    # MARKET ALIGNMENT
    # ========================================================

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Skill Demand Chart",
        "Market Alignment Visualization",
        (
            "Top skills ranked by market demand, "
            "colored by your match status."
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
                    "#4f46e5",
                "✗ Skill Gap":
                    "#e2e8f0",
            },
            height=max(
                400,
                len(chart_rows) * 30,
            ),
        )


        fig.update_layout(
            margin=dict(
                l=0,
                r=10,
                t=10,
                b=10,
            ),
            plot_bgcolor=
                "rgba(0,0,0,0)",
            paper_bgcolor=
                "rgba(0,0,0,0)",
            legend_title_text="",
            yaxis=dict(
                autorange=True
            ),
            xaxis=dict(
                title=
                    "Market Demand (%)",
                gridcolor=
                    "#f1f5f9",
            ),
            font=dict(
                family=
                    "Inter, sans-serif",
                size=12,
            ),
        )


        fig.update_traces(
            marker_line_width=0
        )


        st.plotly_chart(
            fig,
            use_container_width=True,
        )


    # ========================================================
    # SKILLS INVENTORY
    # ========================================================

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Skills Inventory",
        "Skills Detected in Your Resume",
    )


    if profile.all_skills:

        t1, t2, t3 = st.columns(
            3
        )


        with t1:

            st.markdown(
                "**Technical Skills**"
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
                "**Business Skills**"
            )

            skill_chips(
                (
                    profile.business_skills[:8]
                    if profile.business_skills
                    else []
                ),
                "green",
            )


        with t3:

            st.markdown(
                "**Soft Skills**"
            )

            skill_chips(
                (
                    profile.soft_skills[:8]
                    if profile.soft_skills
                    else []
                ),
                "gray",
            )


    else:

        empty_state(
            "🔍",
            "No skills detected",
            (
                "Try using a text-based PDF "
                "with clearly listed skills."
            ),
        )


    # ========================================================
    # MATCHED SKILLS
    # ========================================================

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Matched Skills",
        "Your Strengths for This Role",
        (
            "Skills in your resume "
            "with high market demand."
        ),
    )


    if market_fit.matched_skills:

        match_cols = st.columns(
            2
        )


        for i, skill_data in enumerate(
            market_fit.matched_skills[:8]
        ):

            with match_cols[
                i % 2
            ]:

                with st.container(
                    border=True
                ):

                    st.caption(
                        "MATCHED SKILL"
                    )

                    st.markdown(
                        f"### {skill_data.skill}"
                    )

                    demand_col, level_col = (
                        st.columns(2)
                    )

                    demand_col.metric(
                        "Market Demand",
                        f"{skill_data.demand_percentage}%",
                    )

                    level_col.metric(
                        "Demand Level",
                        skill_data.demand_level,
                    )

                    if skill_data.category:

                        st.caption(
                            f"Category: "
                            f"{skill_data.category}"
                        )


    # ========================================================
    # PRIORITY GAPS
    # ========================================================

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Priority Skill Gaps",
        "Top Gaps to Close",
        (
            "Missing skills ranked by "
            "market demand impact."
        ),
    )


    if market_fit.priority_gaps:

        for gap in market_fit.priority_gaps:

            with st.container(
                border=True
            ):

                gap_left, gap_right = (
                    st.columns(
                        [3, 1]
                    )
                )

                with gap_left:

                    st.markdown(
                        f"### {gap.skill}"
                    )

                    if gap.category:

                        st.caption(
                            gap.category
                        )


                with gap_right:

                    st.metric(
                        "Market Demand",
                        f"{gap.demand_percentage}%",
                    )

                    st.caption(
                        f"Demand Level: "
                        f"{gap.demand_level}"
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

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )


    section_header(
        "Agent Activity",
        "AI Execution Log",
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