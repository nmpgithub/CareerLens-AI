"""
CareerLens AI — Professional Career Roadmap
Detailed personalized 30/60/90-day career development plan.
"""

import os
import sys
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Career Roadmap | CareerLens AI",
    page_icon="🗺️",
    layout="wide",
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    hero_banner,
    section_header,
    skill_chips,
    agent_activity_panel,
    empty_state,
)

from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES
from core.models import CareerLensState


# ============================================================
# UI
# ============================================================

inject_css()
sidebar_branding()

hero_banner(
    badge="Career Roadmap",
    title="Your personalized path",
    title_highlight="to career readiness.",
    subtitle=(
        "Turn your resume skill gaps into a structured 90-day action plan. "
        "Learn what to study, what to practice, what to build, and how to "
        "convert your learning into portfolio, resume and interview evidence."
    ),
)


# ============================================================
# HELPERS
# ============================================================

def load_state():

    if "cl_state" not in st.session_state:
        return None

    try:
        return CareerLensState(
            **st.session_state["cl_state"]
        )

    except Exception as exc:
        print("ROADMAP STATE ERROR:", repr(exc))
        return None


def market_data_for_skill(state, skill_name):

    result = {
        "demand": 0.0,
        "level": "",
        "category": "",
    }

    if (
        state is None
        or state.market_fit is None
        or not skill_name
    ):
        return result

    target = str(skill_name).strip().lower()

    all_market_skills = (
        list(state.market_fit.matched_skills or [])
        + list(state.market_fit.missing_skills or [])
    )

    for item in all_market_skills:

        if str(item.skill).strip().lower() == target:

            result["demand"] = float(
                item.demand_percentage or 0
            )

            result["level"] = item.demand_level or ""
            result["category"] = item.category or ""

            break

    return result


def priority_label(demand, raw_priority):

    if demand >= 25:
        return "High"

    if demand >= 15:
        return "Medium"

    if raw_priority and raw_priority <= 5:
        return "High"

    if raw_priority and raw_priority <= 10:
        return "Medium"

    return "Supporting"


def render_list(items, empty_text="Not specified"):

    if not items:
        st.caption(empty_text)
        return

    for item in items:
        st.markdown(f"- {item}")


# ============================================================
# CURRENT ANALYSIS
# ============================================================

existing_state = load_state()

has_profile = bool(
    existing_state
    and existing_state.candidate_profile
)

has_market = bool(
    existing_state
    and existing_state.market_fit
)


# ============================================================
# DEFAULT TARGET ROLE
# ============================================================

previous_role = ""

if (
    existing_state
    and existing_state.market_fit
    and existing_state.market_fit.target_role
):
    previous_role = existing_state.market_fit.target_role

elif (
    existing_state
    and existing_state.target_role
):
    previous_role = existing_state.target_role

elif st.session_state.get("target_role"):
    previous_role = st.session_state["target_role"]


if previous_role not in SUPPORTED_ROLES:
    previous_role = SUPPORTED_ROLES[0]


# ============================================================
# GENERATE SECTION
# ============================================================

section_header(
    "Generate Roadmap",
    "Build Your Professional 90-Day Plan",
    (
        "CareerLens uses your resume analysis and market skill gaps "
        "to create a practical development plan."
    ),
)


if has_profile and has_market:

    st.success(
        f"✓ Resume analysis detected — "
        f"{existing_state.market_fit.fit_score:.1f}% market fit for "
        f"{existing_state.market_fit.target_role}."
    )

    if existing_state.market_fit.missing_skills:

        top_gaps = sorted(
            existing_state.market_fit.missing_skills,
            key=lambda x: x.demand_percentage,
            reverse=True,
        )[:5]

        st.caption(
            "Highest-demand gaps currently identified:"
        )

        skill_chips(
            [gap.skill for gap in top_gaps]
        )

else:

    st.warning(
        "Resume analysis is required first. Go to Resume Analyzer, "
        "upload your resume and run the analysis before generating "
        "a personalized roadmap."
    )


# ============================================================
# TARGET ROLE
# ============================================================

default_index = (
    SUPPORTED_ROLES.index(previous_role)
    if previous_role in SUPPORTED_ROLES
    else 0
)

target_role = st.selectbox(
    "Target Role",
    SUPPORTED_ROLES,
    index=default_index,
    key="professional_roadmap_role",
)


role_changed = bool(
    existing_state
    and existing_state.market_fit
    and target_role != existing_state.market_fit.target_role
)


if role_changed:

    st.info(
        f"Your previous analysis was for "
        f"{existing_state.market_fit.target_role}. "
        f"CareerLens will recalculate your market fit for "
        f"{target_role} before generating the roadmap."
    )


# ============================================================
# GENERATE BUTTON
# ============================================================

_, button_col, _ = st.columns(
    [2, 1.4, 2]
)

with button_col:

    generate = st.button(
        "🗺️ Generate Professional Roadmap",
        type="primary",
        use_container_width=True,
        disabled=not has_profile,
    )


# ============================================================
# RUN WORKFLOW
# ============================================================

if generate:

    if existing_state is None:

        st.error(
            "Resume analysis could not be loaded."
        )

    else:

        working_state = existing_state.model_copy(
            deep=True
        )

        with st.spinner(
            "Career Roadmap Agent is building your detailed "
            "30/60/90-day development plan..."
        ):

            # Recalculate fit if target role changed.
            if (
                working_state.market_fit is None
                or working_state.market_fit.target_role
                != target_role
            ):

                working_state = run_agent_workflow(
                    intent="analyze_market_fit",
                    target_role=target_role,
                    resume_text=(
                        working_state.resume_text
                        or st.session_state.get(
                            "resume_text",
                            "",
                        )
                    ),
                    existing_state=working_state,
                )


            # Generate detailed roadmap.
            final_state = run_agent_workflow(
                intent="create_roadmap",
                target_role=target_role,
                resume_text=(
                    working_state.resume_text
                    or st.session_state.get(
                        "resume_text",
                        "",
                    )
                ),
                existing_state=working_state,
            )


        st.session_state["cl_state"] = (
            final_state.model_dump()
        )

        st.session_state["target_role"] = (
            target_role
        )

        st.session_state["agent_executions"] = [
            execution.model_dump()
            for execution
            in final_state.agent_executions
        ]


        if final_state.error:

            st.error(
                f"Roadmap generation error: "
                f"{final_state.error}"
            )

        elif final_state.career_roadmap:

            st.success(
                "✓ Professional career roadmap generated."
            )

            st.rerun()

        else:

            st.error(
                "Roadmap workflow completed but no roadmap "
                "was returned."
            )


# ============================================================
# LOAD GENERATED ROADMAP
# ============================================================

state = load_state()


if (
    state is None
    or state.career_roadmap is None
):

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )

    empty_state(
        "🗺️",
        "No roadmap generated yet",
        (
            "Complete Resume Analyzer and click "
            "'Generate Professional Roadmap'."
        ),
    )

    st.stop()


roadmap = state.career_roadmap


# ============================================================
# ROADMAP OVERVIEW
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "Your Roadmap",
    f"90-Day {roadmap.target_role} Development Plan",
    (
        "A structured path from your current skill gaps "
        "to practical career evidence."
    ),
)


# ============================================================
# CURRENT POSITION
# ============================================================

st.markdown("### Your Starting Point")

start_col, fit_col, gap_col, effort_col = st.columns(
    [1.5, 1, 1, 1.3]
)


with start_col:

    with st.container(border=True):

        st.caption("TARGET ROLE")

        st.markdown(
            f"### {roadmap.target_role}"
        )


with fit_col:

    with st.container(border=True):

        fit = (
            state.market_fit.fit_score
            if state.market_fit
            else 0
        )

        st.metric(
            "Current Market Fit",
            f"{fit:.1f}%"
        )


with gap_col:

    with st.container(border=True):

        gaps = (
            len(state.market_fit.missing_skills)
            if state.market_fit
            else len(state.skill_gaps)
        )

        st.metric(
            "Skill Gaps",
            gaps
        )


with effort_col:

    with st.container(border=True):

        st.caption("RECOMMENDED COMMITMENT")

        st.markdown(
            f"**{roadmap.recommended_weekly_commitment or '8–12 hours/week'}**"
        )


if roadmap.starting_point:

    st.info(
        roadmap.starting_point
    )


# ============================================================
# OVERALL STRATEGY
# ============================================================

st.markdown("### Overall Strategy")

with st.container(border=True):

    st.write(
        roadmap.overall_strategy
        or roadmap.roadmap_summary
    )


if roadmap.target_outcome:

    st.success(
        "🎯 Target Outcome: "
        + roadmap.target_outcome
    )


# ============================================================
# PHASE OVERVIEW
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "Roadmap Structure",
    "Your Three Development Phases",
    (
        "Each phase builds on the previous one — from foundations "
        "to applied work and finally job readiness."
    ),
)


phase_columns = st.columns(3)

phase_objects = [
    (
        roadmap.phase_30,
        "1️⃣",
        "Foundation",
        "Days 1–30",
    ),
    (
        roadmap.phase_60,
        "2️⃣",
        "Applied Practice",
        "Days 31–60",
    ),
    (
        roadmap.phase_90,
        "3️⃣",
        "Portfolio & Job Readiness",
        "Days 61–90",
    ),
]


for column, (
    phase,
    icon,
    fallback_name,
    fallback_days,
) in zip(
    phase_columns,
    phase_objects,
):

    with column:

        with st.container(border=True):

            st.markdown(
                f"## {icon} "
                f"{phase.phase if phase else fallback_name}"
            )

            st.caption(
                phase.day_range
                if phase
                else fallback_days
            )

            if phase:

                st.write(
                    phase.objective
                )

                if phase.focus_skills:

                    st.markdown(
                        "**Focus Skills**"
                    )

                    for skill in phase.focus_skills:
                        st.markdown(
                            f"- {skill}"
                        )

                if phase.expected_outputs:

                    st.markdown(
                        "**Expected Outputs**"
                    )

                    for output in phase.expected_outputs:
                        st.markdown(
                            f"- {output}"
                        )

                if phase.success_definition:

                    st.success(
                        "Success: "
                        + phase.success_definition
                    )


# ============================================================
# MILESTONES
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "Milestones",
    "Your 30 / 60 / 90-Day Checkpoints",
    (
        "Use these checkpoints to measure real progress, "
        "not just course completion."
    ),
)


m1, m2, m3 = st.columns(3)


with m1:

    with st.container(border=True):

        st.markdown("### 🗓️ Day 30")

        st.write(
            roadmap.milestone_30
        )


with m2:

    with st.container(border=True):

        st.markdown("### 🛠️ Day 60")

        st.write(
            roadmap.milestone_60
        )


with m3:

    with st.container(border=True):

        st.markdown("### 🚀 Day 90")

        st.write(
            roadmap.milestone_90
        )


# ============================================================
# DETAILED ACTION PLAN
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "Detailed Action Plan",
    "What You Should Actually Do",
    (
        "Open each phase and follow the skill plans step by step."
    ),
)


tab30, tab60, tab90 = st.tabs(
    [
        "📅 Days 1–30",
        "📅 Days 31–60",
        "📅 Days 61–90",
    ]
)


# ============================================================
# DETAILED SKILL PLAN RENDERER
# ============================================================

def render_skill_plan(plan, number):

    market = market_data_for_skill(
        state,
        plan.skill,
    )

    demand = market["demand"]
    category = market["category"]
    level = market["level"]

    priority = priority_label(
        demand,
        plan.priority,
    )


    with st.container(border=True):

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        title_col, demand_col = st.columns(
            [4, 1]
        )


        with title_col:

            st.caption(
                f"SKILL PLAN {number}"
            )

            st.markdown(
                f"## {plan.skill}"
            )

            meta = []

            if category:
                meta.append(category)

            if level:
                meta.append(
                    f"{level} demand"
                )

            if plan.timeframe:
                meta.append(plan.timeframe)

            if plan.difficulty:
                meta.append(
                    f"{plan.difficulty} level"
                )

            if meta:
                st.caption(
                    " • ".join(meta)
                )


        with demand_col:

            if demand:

                st.metric(
                    "Market Demand",
                    f"{demand:.0f}%"
                )

            else:

                st.metric(
                    "Priority",
                    f"#{plan.priority}"
                )


        # ----------------------------------------------------
        # PRIORITY / EFFORT
        # ----------------------------------------------------

        p1, p2, p3 = st.columns(3)

        with p1:
            st.metric(
                "Learning Priority",
                priority
            )

        with p2:
            st.metric(
                "Estimated Effort",
                plan.estimated_hours
                or "8–12 hours"
            )

        with p3:
            st.metric(
                "Weekly Effort",
                plan.weekly_hours
                or "3–4 hours"
            )


        # ----------------------------------------------------
        # WHY + OBJECTIVE
        # ----------------------------------------------------

        st.markdown("### Why This Skill Matters")

        st.write(
            plan.why_it_matters
        )

        if plan.market_relevance:

            st.caption(
                "Market context: "
                + plan.market_relevance
            )


        st.markdown("### Learning Objective")

        st.write(
            plan.learning_objective
        )


        # ----------------------------------------------------
        # TOPICS
        # ----------------------------------------------------

        st.markdown("### 📚 What You Need to Learn")

        if plan.topics_to_learn:

            topic_cols = st.columns(2)

            for index, topic in enumerate(
                plan.topics_to_learn
            ):

                with topic_cols[index % 2]:

                    st.markdown(
                        f"✓ {topic}"
                    )

        else:

            st.caption(
                "Detailed learning topics were not generated."
            )


        # ----------------------------------------------------
        # STEP-BY-STEP ACTIONS
        # ----------------------------------------------------

        st.markdown(
            "### 🧭 Step-by-Step Action Plan"
        )

        if plan.step_by_step_actions:

            for action in plan.step_by_step_actions:

                with st.container(border=True):

                    st.markdown(
                        f"**Step {action.step}: "
                        f"{action.action}**"
                    )

                    if action.expected_output:

                        st.caption(
                            "Expected output: "
                            + action.expected_output
                        )

        else:

            st.write(
                plan.suggested_practice
            )


        # ----------------------------------------------------
        # TOOLS
        # ----------------------------------------------------

        if plan.tools_to_practice:

            st.markdown(
                "### 🛠️ Tools to Practice"
            )

            skill_chips(
                plan.tools_to_practice
            )


        # ----------------------------------------------------
        # PRACTICE EXERCISES
        # ----------------------------------------------------

        st.markdown(
            "### ✍️ Practice Exercises"
        )

        render_list(
            plan.exercises,
            plan.suggested_practice
            or "No exercises specified.",
        )


        # ----------------------------------------------------
        # MINI PROJECT
        # ----------------------------------------------------

        st.markdown(
            "### 💼 Mini-Project"
        )

        st.info(
            plan.mini_project
            or (
                f"Create a practical project "
                f"demonstrating {plan.skill}."
            )
        )


        # ----------------------------------------------------
        # DELIVERABLES
        # ----------------------------------------------------

        left_deliverable, right_success = st.columns(
            2
        )


        with left_deliverable:

            st.markdown(
                "### 📦 Deliverables"
            )

            render_list(
                plan.deliverables
            )


        with right_success:

            st.markdown(
                "### ✅ Success Criteria"
            )

            render_list(
                plan.success_criteria
            )


        # ----------------------------------------------------
        # PORTFOLIO
        # ----------------------------------------------------

        st.markdown(
            "### 🗂️ Portfolio Evidence"
        )

        st.write(
            plan.portfolio_evidence
            or (
                "Keep the completed project artifact "
                "as evidence of practical learning."
            )
        )


        # ----------------------------------------------------
        # RESUME EVIDENCE
        # ----------------------------------------------------

        st.markdown(
            "### 📄 Future Resume Evidence"
        )

        st.warning(
            "Only use this after you actually complete "
            "the suggested project/work."
        )

        if plan.resume_evidence:

            st.write(
                plan.resume_evidence
            )


        if plan.resume_bullet_example:

            st.markdown(
                "**Sample future resume bullet:**"
            )

            st.code(
                plan.resume_bullet_example,
                language=None,
            )


        # ----------------------------------------------------
        # LINKEDIN / PORTFOLIO STORY
        # ----------------------------------------------------

        if plan.linkedin_evidence:

            with st.expander(
                "💬 How to present this on LinkedIn / Portfolio"
            ):

                st.write(
                    plan.linkedin_evidence
                )


        # ----------------------------------------------------
        # INTERVIEW PREP
        # ----------------------------------------------------

        st.markdown(
            "### 🎤 Interview Preparation"
        )


        if plan.interview_readiness_goal:

            st.info(
                "Interview readiness goal: "
                + plan.interview_readiness_goal
            )


        if plan.interview_questions:

            for q_index, question in enumerate(
                plan.interview_questions,
                start=1,
            ):

                with st.expander(
                    f"Question {q_index}: "
                    f"{question.question}"
                ):

                    if question.what_to_cover:

                        st.markdown(
                            "**What your answer should cover:**"
                        )

                        st.write(
                            question.what_to_cover
                        )


        # ----------------------------------------------------
        # RESOURCES
        # ----------------------------------------------------

        st.markdown(
            "### 🔗 Recommended Learning Resources"
        )


        if plan.recommended_resources:

            for resource in plan.recommended_resources:

                with st.container(border=True):

                    st.markdown(
                        f"**{resource.title}**"
                    )

                    details = []

                    if resource.provider:
                        details.append(
                            resource.provider
                        )

                    if resource.resource_type:
                        details.append(
                            resource.resource_type
                        )

                    if details:
                        st.caption(
                            " • ".join(details)
                        )

                    if resource.purpose:
                        st.write(
                            resource.purpose
                        )

                    if resource.url:

                        st.markdown(
                            f"[Open Resource]"
                            f"({resource.url})"
                        )

        else:

            st.caption(
                "Use official documentation and reputable "
                "learning platforms for this skill."
            )


        # ----------------------------------------------------
        # COMPLETION CHECKLIST
        # ----------------------------------------------------

        st.markdown(
            "### ☑️ Completion Checklist"
        )


        if plan.completion_checklist:

            for item in plan.completion_checklist:

                st.checkbox(
                    item,
                    key=(
                        f"roadmap_{plan.timeframe}_"
                        f"{plan.skill}_{item}"
                    ),
                )


        # ----------------------------------------------------
        # FINAL OUTCOME
        # ----------------------------------------------------

        if plan.measurable_outcome:

            st.success(
                "🎯 Measurable Outcome: "
                + plan.measurable_outcome
            )


# ============================================================
# RENDER TABS
# ============================================================

with tab30:

    if roadmap.plan_30_day:

        for index, plan in enumerate(
            roadmap.plan_30_day,
            start=1,
        ):

            render_skill_plan(
                plan,
                index,
            )

    else:

        empty_state(
            "📚",
            "No first-phase plan",
            "No skills were assigned to Days 1–30.",
        )


with tab60:

    if roadmap.plan_60_day:

        for index, plan in enumerate(
            roadmap.plan_60_day,
            start=1,
        ):

            render_skill_plan(
                plan,
                index,
            )

    else:

        empty_state(
            "🛠️",
            "No second-phase plan",
            "No skills were assigned to Days 31–60.",
        )


with tab90:

    if roadmap.plan_90_day:

        for index, plan in enumerate(
            roadmap.plan_90_day,
            start=1,
        ):

            render_skill_plan(
                plan,
                index,
            )

    else:

        empty_state(
            "🚀",
            "No final-phase plan",
            "No skills were assigned to Days 61–90.",
        )


# ============================================================
# WEEK-BY-WEEK SCHEDULE
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "Learning Schedule",
    "How to Use Your 90 Days",
    (
        "Use this sequence to keep your learning structured "
        "and progressively more practical."
    ),
)


schedule = [
    (
        "Days 1–10",
        "LEARN",
        roadmap.daily_1_10,
    ),
    (
        "Days 11–20",
        "PRACTICE",
        roadmap.daily_11_20,
    ),
    (
        "Days 21–30",
        "BUILD",
        roadmap.daily_21_30,
    ),
    (
        "Days 31–60",
        "APPLY",
        roadmap.daily_31_60,
    ),
    (
        "Days 61–90",
        "DEMONSTRATE",
        roadmap.daily_61_90,
    ),
]


for days, stage, description in schedule:

    with st.container(border=True):

        col_days, col_description = st.columns(
            [1, 4]
        )

        with col_days:

            st.caption(stage)

            st.markdown(
                f"### {days}"
            )

        with col_description:

            st.write(
                description
            )


# ============================================================
# FINAL 90-DAY OUTCOME
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

section_header(
    "90-Day Outcome",
    "What You Should Have at the End",
    (
        "The roadmap is complete when you have evidence "
        "of capability — not simply completed courses."
    ),
)


outcome_cols = st.columns(4)


with outcome_cols[0]:

    with st.container(border=True):

        st.markdown("### 🗂️ Portfolio")

        st.write(
            roadmap.final_portfolio_goal
            or (
                "A completed role-specific portfolio case "
                "with documented work samples."
            )
        )


with outcome_cols[1]:

    with st.container(border=True):

        st.markdown("### 📄 Resume")

        st.write(
            roadmap.final_resume_goal
            or (
                "Evidence-based resume bullets from work "
                "actually completed during the roadmap."
            )
        )


with outcome_cols[2]:

    with st.container(border=True):

        st.markdown("### 🎤 Interview")

        st.write(
            roadmap.final_interview_goal
            or (
                "Ability to explain core concepts and "
                "demonstrate practical examples."
            )
        )


with outcome_cols[3]:

    with st.container(border=True):

        st.markdown("### 🎯 Job Readiness")

        st.write(
            roadmap.final_job_readiness_goal
            or (
                "Improved role readiness backed by "
                "practical evidence."
            )
        )


# ============================================================
# ROADMAP INPUTS
# ============================================================

if (
    state.market_fit
    and state.market_fit.missing_skills
):

    st.markdown(
        '<hr class="cl-divider">',
        unsafe_allow_html=True,
    )

    section_header(
        "Roadmap Inputs",
        "Skill Gaps Used to Build This Plan",
        (
            "These gaps came from your resume-to-market "
            "comparison."
        ),
    )


    inputs = sorted(
        state.market_fit.missing_skills,
        key=lambda x: x.demand_percentage,
        reverse=True,
    )[:10]


    skill_chips(
        [item.skill for item in inputs]
    )


# ============================================================
# AGENT ACTIVITY
# ============================================================

st.markdown(
    '<hr class="cl-divider">',
    unsafe_allow_html=True,
)

with st.expander(
    "🤖 Career Roadmap Agent Activity",
    expanded=False,
):

    agent_activity_panel(
        st.session_state.get(
            "agent_executions",
            [],
        )
    )