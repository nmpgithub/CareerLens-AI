"""
CareerLens AI — User Dashboard
Logged-in career intelligence workspace.
"""

import os
import sys
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Dashboard | CareerLens AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core.auth_service import (
    get_user_by_id,
    get_feature_status,
)


# ============================================================
# AUTH CHECK
# ============================================================

if (
    not st.session_state.get("authenticated")
    or not st.session_state.get("user")
):
    st.warning("Please sign in to access your CareerLens dashboard.")

    if st.button("Go to Sign In"):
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
# STYLE
# ============================================================

st.markdown(
    """
<style>

.block-container {
    max-width: 1250px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    letter-spacing: -0.035em;
}

div.stButton > button {
    min-height: 44px;
    border-radius: 10px;
    font-weight: 650;
}

button[kind="primary"] {
    background: linear-gradient(
        135deg,
        #4f46e5,
        #7c3aed
    ) !important;
    color: white !important;
    border: none !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px !important;
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR ACCOUNT
# ============================================================

with st.sidebar:

    st.markdown("## 🎯 CareerLens AI")
    st.caption("CAREER INTELLIGENCE")

    st.divider()

    st.markdown(f"### 👤 {user['name']}")
    st.caption(user["email"])

    if is_pro:
        st.success("💎 CareerLens Pro")
    else:
        st.info("🆓 CareerLens Free")

    st.divider()

    st.markdown("**Your Workspace**")
    st.caption("Use the page navigation to access CareerLens tools.")

    if not is_pro:
        st.write("")
        if st.button(
            "💎 Upgrade to Pro",
            type="primary",
            use_container_width=True,
            key="sidebar_upgrade",
        ):
            st.info("Upgrade & payment page will be connected next.")

    st.divider()

    if st.button(
        "🏠 Public Home",
        use_container_width=True,
    ):
        st.switch_page("app.py")

    if st.button(
        "🚪 Sign Out",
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

st.caption("YOUR CAREERLENS WORKSPACE")

st.title(f"Welcome back, {user['name']} 👋")

if is_pro:
    st.write(
        "You have **CareerLens Pro** access. "
        "Your complete career-intelligence toolkit is available."
    )
else:
    st.write(
        "Explore CareerLens using your free credits. "
        "Upgrade only when you need additional usage and advanced access."
    )


# ============================================================
# ACCOUNT SUMMARY
# ============================================================

st.write("")

c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        st.caption("CURRENT PLAN")
        st.markdown(
            "## 💎 Pro" if is_pro else "## 🆓 Free"
        )

with c2:
    with st.container(border=True):
        st.caption("ACCOUNT")
        st.markdown("## Active")

with c3:
    with st.container(border=True):
        st.caption("TARGET")
        st.markdown("## Career Ready")


# ============================================================
# FREE CREDIT SUMMARY
# ============================================================

if not is_pro:

    st.divider()

    st.caption("YOUR FREE ACCESS")

    st.header("Free credits remaining")

    st.write(
        "Each free credit is connected to this account, "
        "so signing out or refreshing the browser will not reset it."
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

    credit1, credit2, credit3 = st.columns(3)

    with credit1:
        with st.container(border=True):
            st.markdown("### 📄 Resume Analyzer")
            st.metric(
                "Remaining",
                f"{resume_status['remaining']} / {resume_status['limit']}",
            )
            st.caption("Successful analyses")

    with credit2:
        with st.container(border=True):
            st.markdown("### 🎯 JD Match")
            st.metric(
                "Remaining",
                f"{jd_status['remaining']} / {jd_status['limit']}",
            )
            st.caption("Job-description matches")

    with credit3:
        with st.container(border=True):
            st.markdown("### ✨ AI Resume Studio")
            st.metric(
                "Remaining",
                f"{studio_status['remaining']} / {studio_status['limit']}",
            )
            st.caption("Free optimized resume")

    credit4, credit5, credit6 = st.columns(3)

    with credit4:
        with st.container(border=True):
            st.markdown("### 🗺️ Career Roadmap")
            st.metric(
                "Remaining",
                f"{roadmap_status['remaining']} / {roadmap_status['limit']}",
            )
            st.caption("Free roadmap generation")

    with credit5:
        with st.container(border=True):
            st.markdown("### 🎙️ Interview Coach")
            st.metric(
                "Remaining",
                f"{interview_status['remaining']} / {interview_status['limit']}",
            )
            st.caption("Free interview questions")

    with credit6:
        with st.container(border=True):
            st.markdown("### 🤖 AI Career Assistant")
            st.metric(
                "Remaining",
                f"{assistant_status['remaining']} / {assistant_status['limit']}",
            )
            st.caption("Free AI messages")


# ============================================================
# CAREERLENS TOOLS
# ============================================================

st.divider()

st.caption("YOUR TOOLS")

st.header("CareerLens Career Toolkit")

st.write(
    "Choose what you want to work on. "
    "Free users can try every major CareerLens service."
)


# ---------------- ROW 1 ----------------

tool1, tool2, tool3 = st.columns(3)

with tool1:
    with st.container(border=True):

        st.markdown("### 📄 Resume Analyzer")

        st.write(
            "Analyze your resume, calculate market fit "
            "and identify priority skill gaps."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "resume_analyzer",
            )
            st.caption(
                f"🎁 {status['remaining']} free analyses remaining"
            )

        if st.button(
            "Open Resume Analyzer →",
            use_container_width=True,
            key="open_resume_analyzer",
        ):
            st.switch_page(
                "pages/1_Resume_Analyzer.py"
            )


with tool2:
    with st.container(border=True):

        st.markdown("### 📊 Skill Intelligence")

        st.write(
            "Explore market skill demand and understand "
            "which skills matter for your target role."
        )

        st.caption("✓ Included with Free")

        if st.button(
            "Open Skill Intelligence →",
            use_container_width=True,
            key="open_skill",
        ):
            st.switch_page(
                "pages/4_Skill_Intelligence.py"
            )


with tool3:
    with st.container(border=True):

        st.markdown("### 🎯 JD Match")

        st.write(
            "Compare your profile against a job description "
            "and identify missing requirements."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "jd_match",
            )
            st.caption(
                f"🎁 {status['remaining']} free match remaining"
            )

        if st.button(
            "Open JD Match →",
            use_container_width=True,
            key="open_jd",
        ):
            st.switch_page(
                "pages/2_JD_Match.py"
            )


# ---------------- ROW 2 ----------------

tool4, tool5, tool6 = st.columns(3)

with tool4:
    with st.container(border=True):

        st.markdown("### ✨ AI Resume Studio")

        st.write(
            "Create an optimized role-targeted resume "
            "using your actual career information."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "resume_studio",
            )
            st.caption(
                f"🎁 {status['remaining']} free generation remaining"
            )

        if st.button(
            "Open Resume Studio →",
            use_container_width=True,
            key="open_studio",
        ):
            st.switch_page(
                "pages/3_AI_Resume_Studio.py"
            )


with tool5:
    with st.container(border=True):

        st.markdown("### 🗺️ Career Roadmap")

        st.write(
            "Turn your skill gaps into a structured "
            "30/60/90-day development plan."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "career_roadmap",
            )
            st.caption(
                f"🎁 {status['remaining']} free roadmap remaining"
            )

        if st.button(
            "Open Career Roadmap →",
            use_container_width=True,
            key="open_roadmap",
        ):
            st.switch_page(
                "pages/5_Career_Roadmap.py"
            )


with tool6:
    with st.container(border=True):

        st.markdown("### 🎙️ Interview Coach")

        st.write(
            "Practice personalized interview questions "
            "based on your profile and target role."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "interview_coach",
            )
            st.caption(
                f"🎁 {status['remaining']} free questions remaining"
            )

        if st.button(
            "Open Interview Coach →",
            use_container_width=True,
            key="open_interview",
        ):
            st.switch_page(
                "pages/6_Interview_Coach.py"
            )


# ---------------- ROW 3 ----------------

tool7, tool8, tool9 = st.columns(3)

with tool7:
    with st.container(border=True):

        st.markdown("### 📝 Build Resume")

        st.write(
            "Build a structured CareerLens resume "
            "from your career information."
        )

        if st.button(
            "Build Resume →",
            use_container_width=True,
            key="open_build_resume",
        ):
            st.switch_page(
                "pages/1_Build_Resume.py"
            )


with tool8:
    with st.container(border=True):

        st.markdown("### 🤖 AI Career Assistant")

        st.write(
            "Ask personalized career questions using "
            "your CareerLens profile as context."
        )

        if not is_pro:
            status = get_feature_status(
                user["id"],
                "career_assistant",
            )
            st.caption(
                f"🎁 {status['remaining']} free messages remaining"
            )

        if st.button(
            "Open Career Assistant →",
            use_container_width=True,
            key="open_assistant",
        ):
            st.switch_page(
                "pages/7_AI_Career_Assistant.py"
            )


with tool9:
    with st.container(border=True):

        st.markdown("### 🧠 Agent Activity")

        st.write(
            "See how CareerLens specialist agents "
            "process your career workflows."
        )

        st.caption("✓ Included with Free")

        if st.button(
            "View Agent Activity →",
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

    st.divider()

    upgrade_left, upgrade_center, upgrade_right = st.columns(
        [1, 2, 1]
    )

    with upgrade_center:

        with st.container(border=True):

            st.caption("CAREERLENS PRO")

            st.markdown(
                "## 💎 Ready for unlimited access?"
            )

            st.write(
                "Upgrade to CareerLens Pro when your free credits "
                "are complete and continue without Free-plan limits."
            )

            if st.button(
                "View CareerLens Pro →",
                type="primary",
                use_container_width=True,
                key="dashboard_upgrade",
            ):
                st.info(
                    "Next we will connect this to the Pro payment page."
                )