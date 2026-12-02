"""
CareerLens AI — Professional Career Roadmap
Detailed personalized 30/60/90-day career development plan.
"""

import os
import sys
from html import escape
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Career Roadmap | CareerLens AI",
    page_icon=":material/map:",
    layout="wide",
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    skill_chips,
    agent_activity_panel,
    empty_state,
    notice,
    pill,
    icon,
    rich_text,
)

from core.agents import run_agent_workflow
from core.extended_roles import SUPPORTED_ROLES
from core.models import CareerLensState


# ============================================================
# UI
# ============================================================

inject_css()
sidebar_branding()

page_header(
    "Career Roadmap",
    "Turn your resume skill gaps into a structured 90-day action plan: "
    "what to study, practice and build, and how to turn that work into "
    "portfolio, resume and interview evidence.",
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


def render_list(items, empty_text="Not specified", title="", icon_name="arrow-right"):

    heading = block_title(title) if title else ""

    if not items:
        show_html(
            f'{heading}<div class="cl-muted cl-small">'
            f'{inline_html(empty_text)}</div>'
        )
        return

    show_html(
        heading + md_list(items, icon_name)
    )


def show_html(markup):

    # .cl-wrap lets long unbroken strings (emails, URLs) wrap
    # instead of running into the next column.
    st.html(f'<div class="cl-wrap">{markup}</div>')


def block_title(title):

    return f'<div class="cl-card-title">{title}</div>'


def text_html(value):

    # Generated prose: escaped, with its light Markdown kept
    # (paragraphs, line breaks, lists, bold, italic, code).
    return rich_text(value)


def inline_html(value):

    # Generated text that sits inside a sentence, a note or a list
    # item. A single paragraph is returned without its wrapper so it
    # flows inline; anything longer stays a block.
    html = rich_text(value)
    head, tail = '<div class="cl-md"><p>', '</p></div>'

    if html.startswith(head) and html.endswith(tail):
        inner = html[len(head):-len(tail)]
        # One paragraph only (the text itself is escaped, so any
        # "<p" here was written by rich_text).
        if inner.count("<p") == 0:
            return inner

    return html


def md_list(items, icon_name="check"):

    # check_list() markup, with each generated item keeping its
    # inline Markdown instead of showing literal ** and `.
    rows = "".join(
        f'<li>{icon(icon_name, 18)}'
        f'<div class="cl-wrap">{inline_html(item)}</div></li>'
        for item in items
    )

    return f'<ul class="cl-list">{rows}</ul>'


def chips_html(items, variant=""):

    chip_class = f"cl-chip {variant}".strip()

    chips = "".join(
        f'<span class="{chip_class}">{escape(str(item))}</span>'
        for item in items
    )

    return f'<div class="cl-chip-container">{chips}</div>'


def stat_html(value, label):

    return (
        '<div class="cl-stat cl-wrap">'
        f'<div class="cl-stat-value">{escape(str(value))}</div>'
        f'<div class="cl-stat-label">{label}</div>'
        '</div>'
    )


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
    "",
    "Build your professional 90-day plan",
    (
        "CareerLens uses your resume analysis and market skill gaps "
        "to create a practical development plan."
    ),
)


if has_profile and has_market:

    notice(
        "Resume analysis detected",
        f"{existing_state.market_fit.fit_score:.1f}% market fit for "
        f"{escape(str(existing_state.market_fit.target_role))}.",
        tone="success",
    )

    if existing_state.market_fit.missing_skills:

        top_gaps = sorted(
            existing_state.market_fit.missing_skills,
            key=lambda x: x.demand_percentage,
            reverse=True,
        )[:5]

        st.html(
            '<div class="cl-small"><strong>'
            'Highest-demand gaps currently identified'
            '</strong></div>'
            + chips_html(
                [gap.skill for gap in top_gaps],
                "cl-chip-red",
            )
        )

else:

    notice(
        "Resume analysis required",
        "Go to <strong>Resume Analyzer</strong>, upload your resume and "
        "run the analysis before generating a personalized roadmap.",
        tone="warning",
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
    "Target role",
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

    notice(
        "Different role selected",
        f"Your previous analysis was for "
        f"{escape(str(existing_state.market_fit.target_role))}. "
        f"CareerLens will recalculate your market fit for "
        f"{escape(str(target_role))} before generating the roadmap.",
        tone="info",
    )


# ============================================================
# GENERATE BUTTON
# ============================================================

generate = st.button(
    "Generate professional roadmap",
    type="primary",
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
                "Professional career roadmap generated."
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

    st.html('<hr class="cl-divider">')

    empty_state(
        "map",
        "No roadmap generated yet",
        (
            "Complete Resume Analyzer, then select "
            "Generate professional roadmap above."
        ),
    )

    st.stop()


roadmap = state.career_roadmap


# ============================================================
# ROADMAP OVERVIEW
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    f"90-day {escape(str(roadmap.target_role))} development plan",
    (
        "A structured path from your current skill gaps "
        "to practical career evidence."
    ),
)


# ============================================================
# CURRENT POSITION
# ============================================================

fit = (
    state.market_fit.fit_score
    if state.market_fit
    else 0
)

gaps = (
    len(state.market_fit.missing_skills)
    if state.market_fit
    else len(state.skill_gaps)
)

start_col, fit_col, gap_col = st.columns(
    [1.5, 1, 1]
)


with start_col:

    st.html(
        stat_html(roadmap.target_role, "Target role")
    )


with fit_col:

    st.html(
        stat_html(f"{fit:.1f}%", "Current market fit")
    )


with gap_col:

    st.html(
        stat_html(gaps, "Skill gaps")
    )


commitment = (
    roadmap.recommended_weekly_commitment
    or '8–12 hours/week'
)

starting_html = (
    text_html(roadmap.starting_point)
    if roadmap.starting_point
    else ""
)


# ============================================================
# OVERALL STRATEGY
# ============================================================

outcome_html = (
    '<div class="cl-note"><strong>Target outcome:</strong> '
    f'{inline_html(roadmap.target_outcome)}</div>'
    if roadmap.target_outcome
    else ""
)

starting_col, strategy_col = st.columns(
    [1, 1.5]
)


with starting_col:

    show_html(
        '<div class="cl-card">'
        + block_title("Your starting point")
        + starting_html
        + '<div class="cl-note"><strong>Recommended commitment:</strong> '
        + inline_html(commitment)
        + '</div></div>'
    )


with strategy_col:

    show_html(
        '<div class="cl-card">'
        + block_title("Overall strategy")
        + text_html(
            roadmap.overall_strategy
            or roadmap.roadmap_summary
        )
        + outcome_html
        + '</div>'
    )


# ============================================================
# PHASE OVERVIEW
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "Your three development phases",
    (
        "Each phase builds on the previous one — from foundations "
        "to applied work and finally job readiness."
    ),
)


phase_columns = st.columns(3)

phase_objects = [
    (
        roadmap.phase_30,
        1,
        "Foundation",
        "Days 1–30",
    ),
    (
        roadmap.phase_60,
        2,
        "Applied practice",
        "Days 31–60",
    ),
    (
        roadmap.phase_90,
        3,
        "Portfolio and job readiness",
        "Days 61–90",
    ),
]


for column, (
    phase,
    phase_number,
    fallback_name,
    fallback_days,
) in zip(
    phase_columns,
    phase_objects,
):

    with column:

        phase_name = (
            phase.phase if phase else fallback_name
        )

        phase_days = (
            phase.day_range
            if phase
            else fallback_days
        )

        parts = [
            '<div class="cl-card cl-stack cl-wrap">',
            '<div class="cl-row">',
            f'<span class="cl-num">{phase_number}</span>',
            pill(phase_days, "gray") if phase_days else "",
            '</div>',
            block_title(escape(str(phase_name))),
        ]

        if phase:

            parts.append(
                text_html(phase.objective)
            )

            if phase.focus_skills:

                tags = "".join(
                    f'<span class="cl-tag">{escape(str(skill))}</span>'
                    for skill in phase.focus_skills
                )

                parts.append(
                    '<div><div class="cl-small"><strong>Focus skills</strong></div>'
                    f'<div class="cl-tags">{tags}</div></div>'
                )

            if phase.expected_outputs:

                parts.append(
                    '<div><div class="cl-small"><strong>Expected outputs</strong></div>'
                    + md_list(phase.expected_outputs, "arrow-right")
                    + '</div>'
                )

            if phase.success_definition:

                parts.append(
                    '<div class="cl-note"><strong>Success:</strong> '
                    f'{inline_html(phase.success_definition)}</div>'
                )

        parts.append('</div>')

        st.html("".join(parts))


# ============================================================
# MILESTONES
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "Your 30 / 60 / 90-day checkpoints",
    (
        "Use these checkpoints to measure real progress, "
        "not just course completion."
    ),
)


milestones = [
    ("Day 30", roadmap.milestone_30),
    ("Day 60", roadmap.milestone_60),
    ("Day 90", roadmap.milestone_90),
]

show_html(
    '<div class="cl-timeline cl-measure">'
    + "".join(
        '<div class="cl-timeline-item">'
        '<span class="cl-timeline-dot"></span>'
        + block_title(label)
        + text_html(text)
        + '</div>'
        for label, text in milestones
    )
    + '</div>'
)


# ============================================================
# DETAILED ACTION PLAN
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "What you should actually do",
    (
        "Open each phase and follow the skill plans step by step."
    ),
)


tab30, tab60, tab90 = st.tabs(
    [
        "Days 1–30",
        "Days 31–60",
        "Days 61–90",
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

        meta = [f"Skill plan {number}"]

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

        if demand:

            figure_value = f"{demand:.0f}%"
            figure_label = "Market demand"

        else:

            figure_value = f"#{plan.priority}"
            figure_label = "Priority"

        show_html(
            '<div class="cl-row">'
            '<div class="cl-wrap">'
            '<div class="cl-section-title" role="heading" aria-level="3">'
            f'{escape(str(plan.skill))}</div>'
            '<div class="cl-muted cl-small">'
            f'{escape(" · ".join(str(part) for part in meta))}</div>'
            '</div>'
            '<div>'
            f'<div class="cl-stat-value">{escape(figure_value)}</div>'
            f'<div class="cl-stat-label">{figure_label}</div>'
            '</div>'
            '</div>'
        )


        # ----------------------------------------------------
        # PRIORITY / EFFORT + WHY / OBJECTIVE
        # ----------------------------------------------------

        facts_col, why_col = st.columns(
            [1, 2]
        )

        with facts_col:

            facts = [
                ("Learning priority", priority),
                (
                    "Estimated effort",
                    plan.estimated_hours
                    or "8–12 hours",
                ),
                (
                    "Weekly effort",
                    plan.weekly_hours
                    or "3–4 hours",
                ),
            ]

            show_html(
                '<table class="cl-kv">'
                + "".join(
                    f'<tr><td>{label}</td>'
                    f'<td>{escape(str(value))}</td></tr>'
                    for label, value in facts
                )
                + '</table>'
            )

        with why_col:

            context_html = (
                '<div class="cl-muted cl-small">Market context: '
                f'{inline_html(plan.market_relevance)}</div>'
                if plan.market_relevance
                else ""
            )

            show_html(
                block_title("Why this skill matters")
                + '<div class="cl-stack">'
                + text_html(plan.why_it_matters)
                + context_html
                + '</div>'
            )

            show_html(
                block_title("Learning objective")
                + text_html(plan.learning_objective)
            )


        # ----------------------------------------------------
        # TOPICS
        # ----------------------------------------------------

        topics_col, steps_col = st.columns(
            [1, 2]
        )

        with topics_col:

            if plan.topics_to_learn:

                show_html(
                    block_title("What you need to learn")
                    + md_list(plan.topics_to_learn)
                )

            else:

                show_html(
                    block_title("What you need to learn")
                    + '<div class="cl-muted cl-small">'
                    'Detailed learning topics were not generated.</div>'
                )


        # ----------------------------------------------------
        # STEP-BY-STEP ACTIONS
        # ----------------------------------------------------

        with steps_col:

            steps_title = block_title(
                "Step-by-step action plan"
            )

            if plan.step_by_step_actions:

                steps_html = "".join(
                    '<li>'
                    f'<span class="cl-num">{escape(str(action.step))}</span>'
                    '<div class="cl-wrap">'
                    f'<div>{inline_html(action.action)}</div>'
                    + (
                        '<div class="cl-muted cl-small">Expected output: '
                        f'{inline_html(action.expected_output)}</div>'
                        if action.expected_output
                        else ""
                    )
                    + '</div></li>'
                    for action in plan.step_by_step_actions
                )

                show_html(
                    steps_title
                    + f'<ol class="cl-list">{steps_html}</ol>'
                )

            else:

                show_html(
                    steps_title
                    + text_html(plan.suggested_practice)
                )


        # ----------------------------------------------------
        # TOOLS
        # ----------------------------------------------------

        practice_col, project_col = st.columns(
            2
        )

        with practice_col:

            if plan.tools_to_practice:

                show_html(
                    block_title("Tools to practice")
                    + chips_html(plan.tools_to_practice)
                )


            # ------------------------------------------------
            # PRACTICE EXERCISES
            # ------------------------------------------------

            render_list(
                plan.exercises,
                plan.suggested_practice
                or "No exercises specified.",
                title="Practice exercises",
            )


        # ----------------------------------------------------
        # MINI PROJECT
        # ----------------------------------------------------

        with project_col:

            show_html(
                block_title("Mini-project")
                + '<div class="cl-note">'
                + inline_html(
                    plan.mini_project
                    or (
                        f"Create a practical project "
                        f"demonstrating {plan.skill}."
                    )
                )
                + '</div>'
            )


            # ------------------------------------------------
            # PORTFOLIO (the evidence the mini-project leaves)
            # ------------------------------------------------

            show_html(
                block_title("Portfolio evidence")
                + text_html(
                    plan.portfolio_evidence
                    or (
                        "Keep the completed project artifact "
                        "as evidence of practical learning."
                    )
                )
            )


        # ----------------------------------------------------
        # DELIVERABLES
        # ----------------------------------------------------

        left_deliverable, right_success = st.columns(
            2
        )


        with left_deliverable:

            render_list(
                plan.deliverables,
                title="Deliverables",
            )


        with right_success:

            render_list(
                plan.success_criteria,
                title="Success criteria",
                icon_name="check",
            )


        # ----------------------------------------------------
        # RESUME EVIDENCE
        # ----------------------------------------------------

        resume_html = (
            text_html(plan.resume_evidence)
            if plan.resume_evidence
            else ""
        )

        show_html(
            '<div class="cl-measure">'
            + block_title("Future resume evidence")
            + '<div class="cl-notice cl-notice-warning">'
            + icon("alert", 20)
            + '<div>Only use this after you actually complete '
            'the suggested project/work.</div></div>'
            + resume_html
            + '</div>'
        )


        if plan.resume_bullet_example:

            st.html(
                '<div class="cl-small"><strong>'
                'Sample future resume bullet</strong></div>'
            )

            st.code(
                plan.resume_bullet_example,
                language=None,
                wrap_lines=True,
            )


        # ----------------------------------------------------
        # LINKEDIN / PORTFOLIO STORY
        # ----------------------------------------------------

        if plan.linkedin_evidence:

            with st.expander(
                "How to present this on LinkedIn / portfolio"
            ):

                st.write(
                    plan.linkedin_evidence
                )


        # ----------------------------------------------------
        # INTERVIEW PREP
        # ----------------------------------------------------

        goal_html = (
            '<div class="cl-note"><strong>Interview readiness goal:</strong> '
            f'{inline_html(plan.interview_readiness_goal)}</div>'
            if plan.interview_readiness_goal
            else ""
        )

        show_html(
            block_title("Interview preparation")
            + goal_html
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
                            "**What your answer should cover**"
                        )

                        st.write(
                            question.what_to_cover
                        )


        # ----------------------------------------------------
        # RESOURCES
        # ----------------------------------------------------

        resources_title = block_title(
            "Recommended learning resources"
        )


        if plan.recommended_resources:

            resource_rows = []

            for resource in plan.recommended_resources:

                title = inline_html(resource.title)

                details = []

                if resource.provider:
                    details.append(
                        resource.provider
                    )

                if resource.resource_type:
                    details.append(
                        resource.resource_type
                    )

                if resource.url:

                    title_html = (
                        f'<a href="{escape(str(resource.url))}" '
                        'target="_blank" rel="noopener noreferrer">'
                        f'<strong>{title or "Open resource"}</strong></a>'
                    )

                else:

                    title_html = f'<strong>{title}</strong>'

                details_html = (
                    '<div class="cl-muted cl-small">'
                    f'{escape(" · ".join(str(d) for d in details))}</div>'
                    if details
                    else ""
                )

                purpose_html = (
                    f'<div>{inline_html(resource.purpose)}</div>'
                    if resource.purpose
                    else ""
                )

                resource_rows.append(
                    f'<li>{icon("file-text", 18)}'
                    f'<div class="cl-wrap"><div>{title_html}</div>'
                    f'{details_html}{purpose_html}</div></li>'
                )

            show_html(
                resources_title
                + '<ul class="cl-list cl-measure">'
                + "".join(resource_rows)
                + '</ul>'
            )

        else:

            show_html(
                resources_title
                + '<div class="cl-muted cl-small">'
                'Use official documentation and reputable '
                'learning platforms for this skill.</div>'
            )


        # ----------------------------------------------------
        # COMPLETION CHECKLIST
        # ----------------------------------------------------

        show_html(
            block_title("Completion checklist")
            + (
                ""
                if plan.completion_checklist
                else '<div class="cl-muted cl-small">'
                'No checklist items were generated for this skill.</div>'
            )
        )


        if plan.completion_checklist:

            completed = 0

            for item in plan.completion_checklist:

                if st.checkbox(
                    item,
                    key=(
                        f"roadmap_{plan.timeframe}_"
                        f"{plan.skill}_{item}"
                    ),
                ):
                    completed += 1

            st.progress(
                completed / len(plan.completion_checklist),
                text=(
                    f"{completed} of "
                    f"{len(plan.completion_checklist)} complete"
                ),
            )


        # ----------------------------------------------------
        # FINAL OUTCOME
        # ----------------------------------------------------

        if plan.measurable_outcome:

            show_html(
                '<div class="cl-note"><strong>Measurable outcome:</strong> '
                f'{inline_html(plan.measurable_outcome)}</div>'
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
            "inbox",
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
            "inbox",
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
            "inbox",
            "No final-phase plan",
            "No skills were assigned to Days 61–90.",
        )


# ============================================================
# WEEK-BY-WEEK SCHEDULE
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "How to use your 90 days",
    (
        "Use this sequence to keep your learning structured "
        "and progressively more practical."
    ),
)


schedule = [
    (
        "Days 1–10",
        "Learn",
        roadmap.daily_1_10,
    ),
    (
        "Days 11–20",
        "Practice",
        roadmap.daily_11_20,
    ),
    (
        "Days 21–30",
        "Build",
        roadmap.daily_21_30,
    ),
    (
        "Days 31–60",
        "Apply",
        roadmap.daily_31_60,
    ),
    (
        "Days 61–90",
        "Demonstrate",
        roadmap.daily_61_90,
    ),
]


schedule_items = "".join(
    '<div class="cl-timeline-item">'
    '<span class="cl-timeline-dot"></span>'
    + block_title(f"{days} {pill(stage)}")
    + text_html(description)
    + '</div>'
    for days, stage, description in schedule
)

show_html(
    f'<div class="cl-timeline cl-measure">{schedule_items}</div>'
)


# ============================================================
# FINAL 90-DAY OUTCOME
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "What you should have at the end",
    (
        "The roadmap is complete when you have evidence "
        "of capability — not simply completed courses."
    ),
)


outcomes = [
    (
        "Portfolio",
        roadmap.final_portfolio_goal
        or (
            "A completed role-specific portfolio case "
            "with documented work samples."
        ),
    ),
    (
        "Resume",
        roadmap.final_resume_goal
        or (
            "Evidence-based resume bullets from work "
            "actually completed during the roadmap."
        ),
    ),
    (
        "Interview",
        roadmap.final_interview_goal
        or (
            "Ability to explain core concepts and "
            "demonstrate practical examples."
        ),
    ),
    (
        "Job readiness",
        roadmap.final_job_readiness_goal
        or (
            "Improved role readiness backed by "
            "practical evidence."
        ),
    ),
]


for row_start in (0, 2):

    outcome_cols = st.columns(2)

    for outcome_col, (label, goal) in zip(
        outcome_cols,
        outcomes[row_start:row_start + 2],
    ):

        with outcome_col:

            show_html(
                '<div class="cl-card">'
                + block_title(label)
                + text_html(goal)
                + '</div>'
            )


# ============================================================
# ROADMAP INPUTS
# ============================================================

if (
    state.market_fit
    and state.market_fit.missing_skills
):

    st.html('<hr class="cl-divider">')

    section_header(
        "",
        "Skill gaps used to build this plan",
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
        [item.skill for item in inputs],
        "red",
    )


# ============================================================
# AGENT ACTIVITY
# ============================================================

st.html('<hr class="cl-divider">')

with st.expander(
    "Career Roadmap agent activity",
    expanded=False,
):

    agent_activity_panel(
        st.session_state.get(
            "agent_executions",
            [],
        )
    )