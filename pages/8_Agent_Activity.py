"""
CareerLens AI — Agent Activity Monitor
Native Streamlit implementation for reliable rendering.
"""

import os
import sys
from html import escape
import streamlit as st
import pandas as pd

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Agent Activity | CareerLens AI",
    page_icon=":material/monitoring:",
    layout="wide",
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    empty_state,
    notice,
    pill,
    icon,
    rich_text,
)

from core.llm_config import (
    is_llm_available,
    PROVIDER,
)

from core.market_service import load_market_data


# ============================================================
# PAGE SETUP
# ============================================================

inject_css()
sidebar_branding()

page_header(
    "Agent Activity",
    "Monitor the CareerLens multi-agent workflow, inspect the specialist agents, "
    "review this session's execution history and see how LangGraph coordinates them.",
)


# ============================================================
# SYSTEM STATUS
# ============================================================

section_header(
    "",
    "System status",
    "Live status of the AI layer, market dataset and current workflow session.",
)

status1, status2, status3 = st.columns(3)


# ---------------- LLM STATUS ----------------

with status1:

    llm_ok = is_llm_available()

    if llm_ok:

        st.html(
            '<div class="cl-stat cl-stack">'
            '<div class="cl-card-title">Language model</div>'
            f'<div>{pill("Active", "green")}</div>'
            '<div class="cl-small cl-muted">'
            f'Provider: {escape(PROVIDER.title())}'
            '</div>'
            '</div>'
        )

    else:

        st.html(
            '<div class="cl-stat cl-stack">'
            '<div class="cl-card-title">Language model</div>'
            f'<div>{pill("Fallback mode", "amber")}</div>'
            '<div class="cl-small cl-muted">Deterministic fallback available</div>'
            '</div>'
        )


# ---------------- MARKET DATA ----------------

with status2:

    try:

        market_df = load_market_data()

        st.html(
            '<div class="cl-stat cl-stack">'
            '<div class="cl-card-title">Market dataset</div>'
            f'<div>{pill("Loaded", "green")}</div>'
            '<div class="cl-small cl-muted">'
            f'{len(market_df)} market skill records'
            '</div>'
            '</div>'
        )

    except Exception:

        st.html(
            '<div class="cl-stat cl-stack">'
            '<div class="cl-card-title">Market dataset</div>'
            f'<div>{pill("Error", "red")}</div>'
            '<div class="cl-small cl-muted">Market dataset could not be loaded</div>'
            '</div>'
        )


# ---------------- EXECUTIONS ----------------

executions = st.session_state.get(
    "agent_executions",
    [],
)

with status3:

    st.html(
        '<div class="cl-stat cl-stack">'
        '<div class="cl-card-title">Session activity</div>'
        f'<div class="cl-stat-value">{len(executions)}</div>'
        '<div class="cl-small cl-muted">Agent executions logged</div>'
        '</div>'
    )


# ============================================================
# AGENT REGISTRY
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "Registered specialist agents",
    (
        "CareerLens separates career tasks into specialist agents "
        "coordinated through shared workflow state."
    ),
)


agents = [

    {
        "icon": "🧠",
        "name": "Coordinator Agent",
        "role": "Supervisor / Router",
        "description": (
            "Classifies the requested workflow and routes CareerLens "
            "state to the appropriate specialist agent."
        ),
        "tools": [
            "intent_router",
        ],
        "workflows": [
            "analyze_resume",
            "analyze_market_fit",
            "analyze_jd",
            "optimize_resume",
            "create_roadmap",
            "prepare_interview",
        ],
    },

    {
        "icon": "📄",
        "name": "Resume Intelligence Agent",
        "role": "NLP Parser",
        "description": (
            "Extracts a structured candidate profile from resume text "
            "using deterministic NLP with AI-assisted enrichment."
        ),
        "tools": [
            "parse_resume",
            "extract_candidate_profile",
        ],
        "workflows": [
            "analyze_resume",
        ],
    },

    {
        "icon": "📊",
        "name": "Market Intelligence Agent",
        "role": "Market Fit Analyzer",
        "description": (
            "Compares candidate skills with the CareerLens market "
            "dataset and calculates demand-weighted market fit."
        ),
        "tools": [
            "load_market_skills",
            "calculate_market_fit",
        ],
        "workflows": [
            "analyze_market_fit",
        ],
    },

    {
        "icon": "🎯",
        "name": "JD Match Agent",
        "role": "JD Analyzer",
        "description": (
            "Extracts job requirements and compares them with the "
            "candidate profile to calculate job-description alignment."
        ),
        "tools": [
            "extract_jd_requirements",
            "calculate_jd_match",
        ],
        "workflows": [
            "analyze_jd",
        ],
    },

    {
        "icon": "✍️",
        "name": "Resume Optimization Agent",
        "role": "Resume Writer",
        "description": (
            "Creates role-targeted resume content while keeping "
            "candidate claims grounded in the source resume."
        ),
        "tools": [
            "optimize_resume_content",
        ],
        "workflows": [
            "optimize_resume",
            "generate_resume",
        ],
    },

    {
        "icon": "🗺️",
        "name": "Career Roadmap Agent",
        "role": "Learning Planner",
        "description": (
            "Transforms identified skill gaps into a structured "
            "30/60/90-day development plan with practical actions."
        ),
        "tools": [
            "build_career_roadmap",
        ],
        "workflows": [
            "create_roadmap",
        ],
    },

    {
        "icon": "🎙️",
        "name": "Interview Coach Agent",
        "role": "Interview Preparation",
        "description": (
            "Creates personalized interview preparation across HR, "
            "technical, project, behavioral, scenario and weak-area questions."
        ),
        "tools": [
            "generate_interview_questions",
        ],
        "workflows": [
            "prepare_interview",
        ],
    },

    {
        "icon": "🛡️",
        "name": "Verification Agent",
        "role": "Quality Checker",
        "description": (
            "Checks supported generated outputs for unsupported "
            "or potentially fabricated resume claims."
        ),
        "tools": [
            "verify_resume_claims",
        ],
        "workflows": [
            "verify_resume_claims",
        ],
    },
]


# ============================================================
# RENDER REGISTRY
# ============================================================

# Icons from the CareerLens set, by agent name. The registry data above
# keeps its own "icon" values; the page draws these instead.
AGENT_ICONS = {
    "Coordinator Agent": "bot",
    "Resume Intelligence Agent": "file-text",
    "Market Intelligence Agent": "bar-chart",
    "JD Match Agent": "target",
    "Resume Optimization Agent": "pen",
    "Career Roadmap Agent": "map",
    "Interview Coach Agent": "mic",
    "Verification Agent": "shield",
}


# Two cards per row; each row gets its own columns so the reading
# order stays agent by agent when the columns stack on phones.
for index, agent in enumerate(agents):

    if index % 2 == 0:

        registry_cols = st.columns(2)

    tools_html = "".join(
        f'<span class="cl-tag">{escape(str(tool))}</span>'
        for tool in agent["tools"]
    )

    workflows_html = "".join(
        f'<span class="cl-tag">{escape(str(workflow))}</span>'
        for workflow in agent["workflows"]
    )

    with registry_cols[index % 2]:

        st.html(
            '<div class="cl-card cl-stack">'
            '<div class="cl-row">'
            '<div>'
            f'<div class="cl-card-title">{escape(agent["name"])}</div>'
            f'<div class="cl-small cl-muted">{escape(agent["role"])}</div>'
            '</div>'
            '<span class="cl-agent-icon">'
            f'{icon(AGENT_ICONS.get(agent["name"], "bot"), 16)}'
            '</span>'
            '</div>'
            f'<div class="cl-card-body">{escape(agent["description"])}</div>'
            f'<div class="cl-small"><span class="cl-muted">Tools</span> {tools_html}</div>'
            '<div class="cl-small"><span class="cl-muted">Supported workflows</span> '
            f'{workflows_html}</div>'
            '</div>'
        )


# ============================================================
# EXECUTION LOG
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "Agent activity this session",
    (
        "Review which agents ran, what action they performed, "
        "which tools they used and whether verification passed."
    ),
)


executions = st.session_state.get(
    "agent_executions",
    [],
)


if not executions:

    empty_state(
        "bot",
        "No agent activity yet",
        (
            "Run Resume Analyzer, JD Match, AI Resume Studio, "
            "Career Roadmap or Interview Coach to see activity here."
        ),
    )

else:

    # ========================================================
    # SUMMARY METRICS
    # ========================================================

    completed = sum(
        1
        for item in executions
        if str(
            item.get(
                "status",
                "",
            )
        ).lower()
        == "completed"
    )

    failed = sum(
        1
        for item in executions
        if str(
            item.get(
                "status",
                "",
            )
        ).lower()
        == "failed"
    )

    running = sum(
        1
        for item in executions
        if str(
            item.get(
                "status",
                "",
            )
        ).lower()
        == "running"
    )

    verified = sum(
        1
        for item in executions
        if str(
            item.get(
                "verification_status",
                "",
            )
        ).upper()
        == "PASSED"
    )


    m1, m2, m3, m4 = st.columns(4)

    with m1:

        st.html(
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{len(executions)}</div>'
            '<div class="cl-stat-label">Total executions</div>'
            '</div>'
        )

    with m2:

        st.html(
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{completed}</div>'
            '<div class="cl-stat-label">Completed</div>'
            '</div>'
        )

    with m3:

        st.html(
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{failed}</div>'
            '<div class="cl-stat-label">Failed</div>'
            '</div>'
        )

    with m4:

        st.html(
            '<div class="cl-stat">'
            f'<div class="cl-stat-value">{verified}</div>'
            '<div class="cl-stat-label">Verified</div>'
            '</div>'
        )


    if running:

        notice(
            f"{running} agent execution(s) currently marked as running.",
            tone="info",
        )


    # ========================================================
    # EXECUTION TIMELINE
    # One list of steps in a single card, drawn with the same
    # classes as agent_activity_panel; rows are collected in the
    # loop and rendered once after it.
    # ========================================================

    st.markdown("**Execution timeline**")

    timeline_rows = []


    for index, execution in enumerate(
        executions,
        start=1,
    ):

        status = str(
            execution.get(
                "status",
                "running",
            )
            or "running"
        ).lower()

        verification = str(
            execution.get(
                "verification_status",
                "",
            )
            or ""
        ).upper()

        agent_name = str(
            execution.get(
                "agent",
                "Agent",
            )
            or "Agent"
        )

        action = str(
            execution.get(
                "action",
                "",
            )
            or ""
        )

        intent = str(
            execution.get(
                "intent",
                "",
            )
            or ""
        )

        tool = str(
            execution.get(
                "tool_used",
                "",
            )
            or ""
        )

        source = str(
            execution.get(
                "data_source",
                "",
            )
            or ""
        )

        details = str(
            execution.get(
                "details",
                "",
            )
            or ""
        )

        timestamp = str(
            execution.get(
                "timestamp",
                "",
            )
            or ""
        )

        duration = execution.get(
            "duration_ms",
            0,
        )


        # ----------------------------------------------------
        # STATUS ICON
        # ----------------------------------------------------

        if status == "completed":
            status_icon = "check"
            icon_class = "cl-agent-icon-success"

        elif status == "failed":
            status_icon = "x"
            icon_class = "cl-agent-icon-fail"

        else:
            status_icon = "loader"
            icon_class = ""


        # ----------------------------------------------------
        # STATUS BADGE
        # ----------------------------------------------------

        if status == "completed":

            status_badge = pill(
                "Completed",
                "green",
            )

        elif status == "failed":

            status_badge = pill(
                "Failed",
                "red",
            )

        else:

            status_badge = pill(
                "Running",
                "blue",
            )


        action_html = ""

        if action:

            action_html = (
                f'<div class="cl-agent-action">{rich_text(action)}</div>'
            )


        # -----------------------------------------------
        # METADATA
        # -----------------------------------------------

        metadata = []

        if intent:

            metadata.append(
                f"Intent: {escape(intent)}"
            )

        if tool:

            metadata.append(
                f"Tool: {escape(tool)}"
            )

        if source:

            metadata.append(
                f"Source: {escape(source)}"
            )


        # One wrapping key/value line, so long tool and source
        # names wrap as text on phones.
        metadata_html = ""

        if metadata:

            metadata_html = (
                '<div class="cl-agent-details">'
                + " · ".join(metadata)
                + "</div>"
            )


        # -----------------------------------------------
        # DETAILS
        # -----------------------------------------------

        details_html = ""

        if details:

            details_html = (
                f'<div class="cl-agent-details">{rich_text(details)}</div>'
            )


        # -----------------------------------------------
        # VERIFICATION
        # -----------------------------------------------

        verification_badge = ""

        if verification == "PASSED":

            verification_badge = pill(
                "Verification passed",
                "green",
            )

        elif verification == "FAILED":

            verification_badge = pill(
                "Verification failed",
                "red",
            )

        elif verification:

            verification_badge = pill(
                "Verification: "
                + verification.replace("_", " ").lower(),
                "amber",
            )


        # -----------------------------------------------
        # TIME
        # -----------------------------------------------

        time_parts = []

        if timestamp:

            time_parts.append(
                f"Time: {timestamp}"
            )

        if duration:

            time_parts.append(
                f"Duration: {duration} ms"
            )


        time_html = ""

        if time_parts:

            time_html = (
                '<div class="cl-agent-details">'
                + escape(" · ".join(time_parts))
                + "</div>"
            )


        # -----------------------------------------------
        # ROW
        # The status pills follow the agent name inside the text
        # column, so on phones they wrap under the name instead of
        # squeezing the text column into a sliver.
        # -----------------------------------------------

        timeline_rows.append(
            '<div class="cl-agent-step">'
            f'<div class="cl-agent-icon {icon_class}">{icon(status_icon, 16)}</div>'
            '<div class="cl-agent-info cl-wrap cl-measure">'
            f'<div class="cl-agent-name">{escape(agent_name)} '
            f'{status_badge} {verification_badge}</div>'
            f'{action_html}{metadata_html}{details_html}{time_html}'
            '</div>'
            '</div>'
        )


    st.html(
        '<div class="cl-card">'
        + "".join(timeline_rows)
        + "</div>"
    )


    # ========================================================
    # FULL EXECUTION TABLE
    # ========================================================

    with st.expander(
        "Full execution table",
        expanded=False,
    ):

        rows = []

        for item in executions:

            rows.append(
                {
                    "Time": item.get(
                        "timestamp",
                        "",
                    ),

                    "Agent": item.get(
                        "agent",
                        "",
                    ),

                    "Intent": item.get(
                        "intent",
                        "",
                    ),

                    "Action": item.get(
                        "action",
                        "",
                    ),

                    "Tool": item.get(
                        "tool_used",
                        "",
                    ),

                    "Data Source": item.get(
                        "data_source",
                        "",
                    ),

                    "Status": item.get(
                        "status",
                        "",
                    ),

                    "Verification": item.get(
                        "verification_status",
                        "",
                    ),

                    "Duration (ms)": item.get(
                        "duration_ms",
                        0,
                    ),
                }
            )


        execution_df = pd.DataFrame(
            rows
        )

        st.dataframe(
            execution_df,
            hide_index=True,
            use_container_width=True,
        )


# ============================================================
# ARCHITECTURE
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "LangGraph multi-agent workflow",
    (
        "CareerLens uses shared Pydantic state and conditional "
        "routing between specialist workflow nodes."
    ),
)


st.code(
    """
                         USER REQUEST
                              |
                              v
                 +-------------------------+
                 |   COORDINATOR AGENT     |
                 | Intent + State Routing  |
                 +------------+------------+
                              |
       +----------+-----------+-----------+----------+----------+
       |          |           |           |          |          |
       v          v           v           v          v          v
   RESUME      MARKET       JD MATCH    RESUME     CAREER    INTERVIEW
INTELLIGENCE INTELLIGENCE    AGENT      OPTIM.     ROADMAP     COACH
   AGENT       AGENT                    AGENT       AGENT       AGENT
       |          |           |           |          |          |
       |          |           |           v          |          |
       |          |           |      VERIFICATION    |          |
       |          |           |         AGENT        |          |
       |          |           |           |          |          |
       +----------+-----------+-----------+----------+----------+
                              |
                              v
                       CareerLensState
                              |
                              v
                       STREAMLIT UI
""",
    language=None,
)


# ============================================================
# ARCHITECTURE DETAILS
# ============================================================

architecture1, architecture2 = st.columns(
    2
)


with architecture1:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title">Orchestration</div>'
        '<div class="cl-card-body">'
        "LangGraph <code>StateGraph</code> coordinates workflow nodes "
        "and routes execution according to the requested intent."
        "</div>"
        "</div>"
    )

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title">Shared state</div>'
        '<div class="cl-card-body">'
        "<code>CareerLensState</code> is the shared Pydantic object used "
        "to carry candidate profile, market analysis, JD analysis, "
        "roadmap, interview preparation and other structured results."
        "</div>"
        "</div>"
    )


with architecture2:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title">Intelligence layer</div>'
        '<div class="cl-card-body">'
        "Deterministic services perform structured parsing, "
        "market scoring and calculations. AI is used for selected "
        "enrichment and generation tasks."
        "</div>"
        "</div>"
    )

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title">Verification</div>'
        '<div class="cl-card-body">'
        "The Verification Agent checks supported generated outputs "
        "for factual grounding and records verification status "
        "when applicable."
        "</div>"
        "</div>"
    )


# ============================================================
# HOW IT WORKS
# ============================================================

st.html('<hr class="cl-divider">')

section_header(
    "",
    "How CareerLens processes a request",
    "A simple four-step view of the multi-agent workflow.",
)


flow1, flow2, flow3, flow4 = st.columns(
    4
)


with flow1:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title"><span class="cl-num">1</span> Request</div>'
        '<div class="cl-card-body">'
        "The user starts a workflow such as resume analysis, "
        "JD matching or interview preparation."
        "</div>"
        "</div>"
    )


with flow2:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title"><span class="cl-num">2</span> Route</div>'
        '<div class="cl-card-body">'
        "The Coordinator Agent identifies the requested intent "
        "and routes CareerLensState to the correct specialist."
        "</div>"
        "</div>"
    )


with flow3:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title"><span class="cl-num">3</span> Analyze</div>'
        '<div class="cl-card-body">'
        "The specialist agent uses deterministic services, "
        "market data and AI enrichment where appropriate."
        "</div>"
        "</div>"
    )


with flow4:

    st.html(
        '<div class="cl-card">'
        '<div class="cl-card-title"><span class="cl-num">4</span> Deliver</div>'
        '<div class="cl-card-body">'
        "The result is written back to shared state and "
        "displayed through the Streamlit interface."
        "</div>"
        "</div>"
    )


# ============================================================
# SESSION NOTE
# ============================================================

notice(
    "About the execution counter",
    "The execution counter represents agent executions recorded "
    "in the current Streamlit session. It is different from the number "
    "of specialist agents registered in CareerLens. Restarting the app "
    "may reset session-level execution history.",
    tone="info",
)