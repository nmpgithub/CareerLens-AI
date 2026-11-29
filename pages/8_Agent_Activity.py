"""
CareerLens AI — Agent Activity Monitor
Native Streamlit implementation for reliable rendering.
"""

import os
import sys
import streamlit as st
import pandas as pd

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Agent Activity | CareerLens AI",
    page_icon="🤖",
    layout="wide",
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    hero_banner,
    section_header,
    empty_state,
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

hero_banner(
    badge="Agent Activity Monitor",
    title="See your agents",
    title_highlight="working in real-time.",
    subtitle=(
        "Monitor the CareerLens multi-agent workflow, inspect specialist "
        "agents, review execution history, and understand how LangGraph "
        "coordinates career intelligence tasks."
    ),
)


# ============================================================
# SYSTEM STATUS
# ============================================================

section_header(
    "System Status",
    "CareerLens Multi-Agent Platform",
    "Live status of the AI layer, market dataset and current workflow session.",
)

status1, status2, status3 = st.columns(3)


# ---------------- LLM STATUS ----------------

with status1:

    with st.container(border=True):

        st.caption("LANGUAGE MODEL")

        llm_ok = is_llm_available()

        if llm_ok:

            st.markdown("## 🟢 Active")

            st.caption(
                f"Provider: {PROVIDER.title()}"
            )

        else:

            st.markdown("## 🟡 Fallback Mode")

            st.caption(
                "Deterministic fallback available"
            )


# ---------------- MARKET DATA ----------------

with status2:

    with st.container(border=True):

        st.caption("MARKET DATASET")

        try:

            market_df = load_market_data()

            st.markdown("## 📊 Loaded")

            st.caption(
                f"{len(market_df)} market skill records"
            )

        except Exception:

            st.markdown("## 🔴 Error")

            st.caption(
                "Market dataset could not be loaded"
            )


# ---------------- EXECUTIONS ----------------

executions = st.session_state.get(
    "agent_executions",
    [],
)

with status3:

    with st.container(border=True):

        st.caption("SESSION ACTIVITY")

        st.markdown(
            f"## 🤖 {len(executions)}"
        )

        st.caption(
            "Agent executions logged"
        )


# ============================================================
# AGENT REGISTRY
# ============================================================

st.divider()

section_header(
    "Agent Registry",
    "Registered Specialist Agents",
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

for agent in agents:

    with st.container(border=True):

        icon_col, main_col = st.columns(
            [0.5, 8]
        )

        with icon_col:

            st.markdown(
                f"## {agent['icon']}"
            )

        with main_col:

            heading_col, tool_col = st.columns(
                [3, 2]
            )

            with heading_col:

                st.markdown(
                    f"### {agent['name']}"
                )

                st.caption(
                    agent["role"].upper()
                )

            with tool_col:

                st.caption("TOOLS")

                st.code(
                    ", ".join(
                        agent["tools"]
                    ),
                    language=None,
                )

            st.write(
                agent["description"]
            )

            st.caption(
                "SUPPORTED WORKFLOWS"
            )

            st.markdown(
                " · ".join(
                    f"`{workflow}`"
                    for workflow in agent["workflows"]
                )
            )


# ============================================================
# EXECUTION LOG
# ============================================================

st.divider()

section_header(
    "Execution Log",
    "Agent Activity This Session",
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
        "🤖",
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

    m1.metric(
        "Total Executions",
        len(executions),
    )

    m2.metric(
        "Completed",
        completed,
    )

    m3.metric(
        "Failed",
        failed,
    )

    m4.metric(
        "Verified",
        verified,
    )


    if running:

        st.info(
            f"⟳ {running} agent execution(s) currently marked as running."
        )


    # ========================================================
    # NATIVE STREAMLIT EXECUTION CARDS
    # ========================================================

    st.markdown("### Execution Timeline")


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
            status_icon = "✅"

        elif status == "failed":
            status_icon = "❌"

        else:
            status_icon = "⟳"


        # ----------------------------------------------------
        # CARD
        # ----------------------------------------------------

        with st.container(border=True):

            top_left, top_right = st.columns(
                [4, 1.3]
            )


            with top_left:

                st.markdown(
                    f"### {status_icon} {agent_name}"
                )

                if action:

                    st.write(
                        action
                    )


            with top_right:

                if status == "completed":

                    st.success(
                        "Completed"
                    )

                elif status == "failed":

                    st.error(
                        "Failed"
                    )

                else:

                    st.info(
                        "Running"
                    )


            # -----------------------------------------------
            # METADATA
            # -----------------------------------------------

            metadata = []

            if intent:

                metadata.append(
                    f"**Intent:** `{intent}`"
                )

            if tool:

                metadata.append(
                    f"**Tool:** `{tool}`"
                )

            if source:

                metadata.append(
                    f"**Source:** {source}"
                )


            if metadata:

                st.markdown(
                    " &nbsp;&nbsp; | &nbsp;&nbsp; ".join(
                        metadata
                    )
                )


            # -----------------------------------------------
            # DETAILS
            # -----------------------------------------------

            if details:

                st.caption(
                    details
                )


            # -----------------------------------------------
            # VERIFICATION
            # -----------------------------------------------

            if verification == "PASSED":

                st.success(
                    "🛡️ Verification: PASSED"
                )

            elif verification == "FAILED":

                st.error(
                    "🛡️ Verification: FAILED"
                )

            elif verification:

                st.warning(
                    f"🛡️ Verification: {verification}"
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


            if time_parts:

                st.caption(
                    " • ".join(
                        time_parts
                    )
                )


    # ========================================================
    # FULL EXECUTION TABLE
    # ========================================================

    with st.expander(
        "📋 Full Execution Table",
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

st.divider()

section_header(
    "Architecture",
    "LangGraph Multi-Agent Workflow",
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

    with st.container(border=True):

        st.markdown(
            "### 🧠 Orchestration"
        )

        st.write(
            "LangGraph `StateGraph` coordinates workflow nodes "
            "and routes execution according to the requested intent."
        )


    with st.container(border=True):

        st.markdown(
            "### 📦 Shared State"
        )

        st.write(
            "`CareerLensState` is the shared Pydantic object used "
            "to carry candidate profile, market analysis, JD analysis, "
            "roadmap, interview preparation and other structured results."
        )


with architecture2:

    with st.container(border=True):

        st.markdown(
            "### 🛠️ Intelligence Layer"
        )

        st.write(
            "Deterministic services perform structured parsing, "
            "market scoring and calculations. AI is used for selected "
            "enrichment and generation tasks."
        )


    with st.container(border=True):

        st.markdown(
            "### 🛡️ Verification"
        )

        st.write(
            "The Verification Agent checks supported generated outputs "
            "for factual grounding and records verification status "
            "when applicable."
        )


# ============================================================
# HOW IT WORKS
# ============================================================

st.divider()

section_header(
    "Execution Flow",
    "How CareerLens Processes a Request",
    "A simple four-step view of the multi-agent workflow.",
)


flow1, flow2, flow3, flow4 = st.columns(
    4
)


with flow1:

    with st.container(border=True):

        st.markdown(
            "### 1️⃣ Request"
        )

        st.write(
            "The user starts a workflow such as resume analysis, "
            "JD matching or interview preparation."
        )


with flow2:

    with st.container(border=True):

        st.markdown(
            "### 2️⃣ Route"
        )

        st.write(
            "The Coordinator Agent identifies the requested intent "
            "and routes CareerLensState to the correct specialist."
        )


with flow3:

    with st.container(border=True):

        st.markdown(
            "### 3️⃣ Analyze"
        )

        st.write(
            "The specialist agent uses deterministic services, "
            "market data and AI enrichment where appropriate."
        )


with flow4:

    with st.container(border=True):

        st.markdown(
            "### 4️⃣ Deliver"
        )

        st.write(
            "The result is written back to shared state and "
            "displayed through the Streamlit interface."
        )


# ============================================================
# SESSION NOTE
# ============================================================

st.info(
    "ℹ️ The execution counter represents agent executions recorded "
    "in the current Streamlit session. It is different from the number "
    "of specialist agents registered in CareerLens. Restarting the app "
    "may reset session-level execution history."
)