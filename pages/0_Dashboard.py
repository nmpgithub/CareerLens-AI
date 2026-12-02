"""
CareerLens AI — User Dashboard
Logged-in career intelligence workspace.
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
    page_title="Dashboard | CareerLens AI",
    page_icon=":material/space_dashboard:",
    layout="wide",
    initial_sidebar_state="auto",
)

from core.auth_service import (
    get_user_by_id,
    get_feature_status,
)
from core.ui_components import (
    inject_css, sidebar_branding, page_header, section_header,
    notice, pill, icon, card_grid,
)

inject_css()
sidebar_branding()


def _credit_tile(title, status, caption):
    """A free-credit tile: remaining / limit, what it counts, and a meter."""
    remaining, limit = status["remaining"], status["limit"]
    try:
        pct = max(0, min(100, round(remaining / limit * 100)))
    except (TypeError, ZeroDivisionError):
        pct = 0
    return (
        '<div class="cl-stat cl-stack">'
        f'<div class="cl-card-title">{title}</div>'
        f'<div class="cl-stat-value">{escape(str(remaining))} / {escape(str(limit))} '
        '<span class="cl-stat-label">remaining</span></div>'
        f'<div class="cl-stat-label">{caption}</div>'
        f'<div class="cl-meter" role="meter" aria-label="{title} credits remaining" '
        f'aria-valuemin="0" aria-valuemax="100" aria-valuenow="{pct}">'
        f'<i style="width:{pct}%"></i></div>'
        '</div>'
    )


def _tool_card(icon_name, title, body, badge=""):
    """Top of a tool card: icon tile, name, one line and an optional pill."""
    badge_row = f"<div>{badge}</div>" if badge else ""
    return (
        '<div class="cl-stack">'
        f'<div class="cl-agent-icon">{icon(icon_name, 18)}</div>'
        f'<div><div class="cl-card-title">{title}</div>'
        f'<div class="cl-card-body">{body}</div></div>'
        f"{badge_row}"
        "</div>"
    )


# ============================================================
# AUTH CHECK
# ============================================================

if (
    not st.session_state.get("authenticated")
    or not st.session_state.get("user")
):
    page_header("Dashboard")

    notice(
        "Sign in required",
        "Please sign in to access your CareerLens dashboard.",
        tone="warning",
    )

    if st.button("Go to sign in", type="primary"):
        st.switch_page("pages/0_Login.py")

    st.stop()


# ============================================================
# CURRENT USER
# ============================================================

session_user = st.session_state.user

user = get_user_by_id(
    session_user["id"]
)

if not user:
    st.session_state.authenticated = False
    st.session_state.user = None
    st.switch_page("pages/0_Login.py")
    st.stop()

# Refresh session plan from database
st.session_state.user["plan"] = user["plan"]

is_pro = user["plan"] == "Pro"


# ============================================================
# SIDEBAR ACCOUNT
# Brand and app navigation come from sidebar_branding() above;
# the account block sits below the nav.
# ============================================================

with st.sidebar:

    st.divider()

    if is_pro:
        plan_pill = pill("CareerLens Pro")
    else:
        plan_pill = pill("CareerLens Free", "gray")

    st.html(
        '<div class="cl-stack cl-wrap">'
        f'<div><div class="cl-brand-name">{escape(str(user["name"]))}</div>'
        f'<div class="cl-brand-sub">{escape(str(user["email"]))}</div></div>'
        f"<div>{plan_pill}</div>"
        "</div>"
    )

    if not is_pro:
        if st.button(
            "Upgrade to Pro",
            type="primary",
            use_container_width=True,
            key="sidebar_upgrade",
        ):
            st.info("Upgrade & payment page will be connected next.")

    st.divider()

    if st.button(
        "Public home",
        icon=":material/home:",
        use_container_width=True,
    ):
        st.switch_page("app.py")

    if st.button(
        "Sign out",
        icon=":material/logout:",
        use_container_width=True,
    ):
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.pop("cl_state", None)
        st.session_state.pop("agent_executions", None)
        st.session_state.pop("chat_messages", None)

        st.switch_page("app.py")


# ============================================================
# HEADER
# ============================================================

if is_pro:
    page_header(
        "Dashboard",
        f"Welcome back, {escape(str(user['name']))}. "
        "You have CareerLens Pro access, and your complete "
        "career-intelligence toolkit is available.",
    )
else:
    page_header(
        "Dashboard",
        f"Welcome back, {escape(str(user['name']))}. "
        "Explore CareerLens using your free credits, and upgrade only "
        "when you need additional usage and advanced access.",
    )


# ============================================================
# FREE CREDIT SUMMARY
# ============================================================

if not is_pro:

    section_header(
        "",
        "Free credits remaining",
        "Each free credit is connected to this account, "
        "so signing out or refreshing the browser will not reset it.",
    )

    resume_status = get_feature_status(
        user["id"],
        "resume_analyzer",
    )

    jd_status = get_feature_status(
        user["id"],
        "jd_match",
    )

    studio_status = get_feature_status(
        user["id"],
        "resume_studio",
    )

    roadmap_status = get_feature_status(
        user["id"],
        "career_roadmap",
    )

    interview_status = get_feature_status(
        user["id"],
        "interview_coach",
    )

    assistant_status = get_feature_status(
        user["id"],
        "career_assistant",
    )

    st.html(card_grid([
        _credit_tile(
            "Resume Analyzer", resume_status, "Successful analyses",
        ),
        _credit_tile(
            "JD Match", jd_status, "Job-description matches",
        ),
        _credit_tile(
            "AI Resume Studio", studio_status, "Optimized resume",
        ),
        _credit_tile(
            "Career Roadmap", roadmap_status, "Roadmap generation",
        ),
        _credit_tile(
            "Interview Coach", interview_status, "Interview questions",
        ),
        _credit_tile(
            "AI Career Assistant", assistant_status, "AI messages",
        ),
    ]))


# ============================================================
# CAREERLENS TOOLS
# ============================================================

# The page header already draws a rule; a second one only separates
# the toolkit from the credit section when that section is shown.
if not is_pro:
    st.html('<hr class="cl-divider">')

section_header(
    "",
    "CareerLens career toolkit",
    "Choose what you want to work on. "
    "Free users can try every major CareerLens service.",
)


# ---------------- ROW 1 ----------------

tool1, tool2, tool3 = st.columns(3)

with tool1:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "resume_analyzer",
            )
            badge = pill(
                f"{status['remaining']} free analyses remaining"
            )

        st.html(_tool_card(
            "file-text",
            "Resume Analyzer",
            "Analyze your resume, calculate market fit "
            "and identify priority skill gaps.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open Resume Analyzer",
            use_container_width=True,
            key="open_resume_analyzer",
        ):
            st.switch_page(
                "pages/1_Resume_Analyzer.py"
            )


with tool2:
    with st.container(border=True, height="stretch"):

        st.html(_tool_card(
            "bar-chart",
            "Skill Intelligence",
            "Explore market skill demand and understand "
            "which skills matter for your target role.",
            pill("Included with Free", "green"),
        ))
        st.space("stretch")

        if st.button(
            "Open Skill Intelligence",
            use_container_width=True,
            key="open_skill",
        ):
            st.switch_page(
                "pages/4_Skill_Intelligence.py"
            )


with tool3:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "jd_match",
            )
            badge = pill(
                f"{status['remaining']} free match remaining"
            )

        st.html(_tool_card(
            "target",
            "JD Match",
            "Compare your profile against a job description "
            "and identify missing requirements.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open JD Match",
            use_container_width=True,
            key="open_jd",
        ):
            st.switch_page(
                "pages/2_JD_Match.py"
            )


# ---------------- ROW 2 ----------------

tool4, tool5, tool6 = st.columns(3)

with tool4:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "resume_studio",
            )
            badge = pill(
                f"{status['remaining']} free generation remaining"
            )

        st.html(_tool_card(
            "pen",
            "AI Resume Studio",
            "Create an optimized role-targeted resume "
            "using your actual career information.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open Resume Studio",
            use_container_width=True,
            key="open_studio",
        ):
            st.switch_page(
                "pages/3_AI_Resume_Studio.py"
            )


with tool5:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "career_roadmap",
            )
            badge = pill(
                f"{status['remaining']} free roadmap remaining"
            )

        st.html(_tool_card(
            "map",
            "Career Roadmap",
            "Turn your skill gaps into a structured "
            "30/60/90-day development plan.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open Career Roadmap",
            use_container_width=True,
            key="open_roadmap",
        ):
            st.switch_page(
                "pages/5_Career_Roadmap.py"
            )


with tool6:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "interview_coach",
            )
            badge = pill(
                f"{status['remaining']} free questions remaining"
            )

        st.html(_tool_card(
            "mic",
            "Interview Coach",
            "Practice personalized interview questions "
            "based on your profile and target role.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open Interview Coach",
            use_container_width=True,
            key="open_interview",
        ):
            st.switch_page(
                "pages/6_Interview_Coach.py"
            )


# ---------------- ROW 3 ----------------

tool7, tool8, tool9 = st.columns(3)

with tool7:
    with st.container(border=True, height="stretch"):

        st.html(_tool_card(
            "wrench",
            "Build Resume",
            "Build a structured CareerLens resume "
            "from your career information.",
        ))
        st.space("stretch")

        if st.button(
            "Build your resume",
            use_container_width=True,
            key="open_build_resume",
        ):
            st.switch_page(
                "pages/1_Build_Resume.py"
            )


with tool8:
    with st.container(border=True, height="stretch"):

        badge = ""
        if not is_pro:
            status = get_feature_status(
                user["id"],
                "career_assistant",
            )
            badge = pill(
                f"{status['remaining']} free messages remaining"
            )

        st.html(_tool_card(
            "message",
            "AI Career Assistant",
            "Ask personalized career questions using "
            "your CareerLens profile as context.",
            badge,
        ))
        st.space("stretch")

        if st.button(
            "Open Career Assistant",
            use_container_width=True,
            key="open_assistant",
        ):
            st.switch_page(
                "pages/7_AI_Career_Assistant.py"
            )


with tool9:
    with st.container(border=True, height="stretch"):

        st.html(_tool_card(
            "activity",
            "Agent Activity",
            "See how CareerLens specialist agents "
            "process your career workflows.",
            pill("Included with Free", "green"),
        ))
        st.space("stretch")

        if st.button(
            "View Agent Activity",
            use_container_width=True,
            key="open_agents",
        ):
            st.switch_page(
                "pages/8_Agent_Activity.py"
            )


# ============================================================
# UPGRADE CTA
# ============================================================

if not is_pro:

    st.html('<hr class="cl-divider">')

    with st.container(border=True):

        st.html(
            '<div class="cl-card-title">Ready for unlimited access?</div>'
            '<div class="cl-card-body">Upgrade to CareerLens Pro when your free credits '
            "are complete and continue without Free-plan limits.</div>"
        )

        if st.button(
            "View CareerLens Pro",
            type="primary",
            key="dashboard_upgrade",
        ):
            st.info(
                "Next we will connect this to the Pro payment page."
            )