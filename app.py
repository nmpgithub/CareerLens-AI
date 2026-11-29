"""
CareerLens AI — Premium Public Landing Page
Native Streamlit implementation.
"""

import os
import sys
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="CareerLens AI | Career Intelligence Platform",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from core.extended_roles import SUPPORTED_ROLES


# ============================================================
# SESSION DEFAULTS
# ============================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


# ============================================================
# CAREERLENS LANDING PAGE DESIGN
# ============================================================

st.markdown(
    """
<style>

/* ---------------------------------------------------------
   PAGE
--------------------------------------------------------- */

[data-testid="stSidebar"] {
    display: none !important;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

/* IMPORTANT: prevents top content from being cut */
.block-container {
    max-width: 1280px !important;
    padding-top: 4.5rem !important;
    padding-bottom: 4rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
}

/* Keep Streamlit header clean */
header[data-testid="stHeader"] {
    background: rgba(255,255,255,0.95);
}

/* ---------------------------------------------------------
   TYPOGRAPHY
--------------------------------------------------------- */

h1 {
    font-size: 3.4rem !important;
    line-height: 1.08 !important;
    letter-spacing: -0.055em !important;
    color: #0f172a !important;
}

h2 {
    letter-spacing: -0.035em !important;
    color: #0f172a !important;
}

h3 {
    letter-spacing: -0.02em !important;
    color: #0f172a !important;
}

p {
    line-height: 1.7 !important;
}

/* ---------------------------------------------------------
   BUTTONS
--------------------------------------------------------- */

div.stButton > button {
    border-radius: 11px !important;
    min-height: 46px !important;
    font-weight: 700 !important;
    transition: all 0.18s ease !important;
}

div.stButton > button:hover {
    transform: translateY(-1px);
}

/* PRIMARY = CAREERLENS PURPLE */
button[kind="primary"] {
    background: linear-gradient(
        135deg,
        #4f46e5,
        #7c3aed
    ) !important;

    border: none !important;
    color: white !important;
    box-shadow: 0 7px 20px rgba(79,70,229,0.22) !important;
}

button[kind="primary"]:hover {
    background: linear-gradient(
        135deg,
        #4338ca,
        #6d28d9
    ) !important;
}

/* ---------------------------------------------------------
   CARDS
--------------------------------------------------------- */

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px !important;
    border-color: #e2e8f0 !important;
    background: #ffffff !important;
    box-shadow: 0 4px 18px rgba(15,23,42,0.04);
}

/* ---------------------------------------------------------
   METRICS
--------------------------------------------------------- */

[data-testid="stMetric"] {
    padding: 0.4rem 0;
}

[data-testid="stMetricValue"] {
    color: #0f172a;
    font-weight: 800;
}

/* ---------------------------------------------------------
   INFO / SUCCESS BOXES
--------------------------------------------------------- */

[data-testid="stAlert"] {
    border-radius: 10px !important;
}

/* ---------------------------------------------------------
   MOBILE / SMALLER SCREEN SAFETY
--------------------------------------------------------- */

@media (max-width: 900px) {

    .block-container {
        padding-top: 4rem !important;
        padding-left: 1.2rem !important;
        padding-right: 1.2rem !important;
    }

    h1 {
        font-size: 2.5rem !important;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# NAVBAR
# ============================================================

brand_col, empty_col, sign_col, start_col = st.columns(
    [3.2, 4.6, 1.1, 1.5],
    vertical_alignment="center",
)


with brand_col:

    st.markdown(
        "## 🎯 CareerLens AI"
    )

    st.caption(
        "CAREER INTELLIGENCE PLATFORM"
    )


with sign_col:

    if st.session_state.authenticated:

        if st.button(
            "Dashboard",
            use_container_width=True,
            key="nav_dashboard",
        ):

            st.switch_page(
                "pages/1_Resume_Analyzer.py"
            )

    else:

        if st.button(
            "Sign In",
            use_container_width=True,
            key="nav_signin",
        ):

            st.switch_page(
                "pages/0_Login.py"
            )


with start_col:

    if st.session_state.authenticated:

        user = (
            st.session_state.user
            or {}
        )

        st.success(
            f"✓ {user.get('plan', 'Free')} Plan"
        )

    else:

        if st.button(
            "Get Started Free",
            type="primary",
            use_container_width=True,
            key="nav_start",
        ):

            st.switch_page(
                "pages/0_Login.py"
            )


st.divider()


# ============================================================
# HERO
# ============================================================

hero_left, hero_right = st.columns(
    [1.45, 1],
    gap="large",
    vertical_alignment="center",
)


with hero_left:

    st.caption(
        "✦ AI-POWERED CAREER INTELLIGENCE"
    )

    st.title(
        "Know where you stand. Know what to improve."
    )

    st.markdown(
        "## Get career-ready with intelligence."
    )

    st.write(
        """
CareerLens AI turns your resume into a personalized career strategy.
Understand your market fit, discover the skills holding you back,
match yourself against real job requirements and build a clear path
toward your target role.
"""
    )

    st.markdown(
        "**One profile. One career context. Multiple intelligent tools.**"
    )

    st.write("")

    hero_btn1, hero_btn2 = st.columns(
        [1, 1]
    )


    with hero_btn1:

        if st.button(
            "🚀 Analyze My Career Free",
            type="primary",
            use_container_width=True,
            key="hero_free",
        ):

            if st.session_state.authenticated:

                st.switch_page(
                    "pages/1_Resume_Analyzer.py"
                )

            else:

                st.switch_page(
                    "pages/0_Login.py"
                )


    with hero_btn2:

        if st.button(
            "💎 Explore CareerLens Pro",
            use_container_width=True,
            key="hero_pro",
        ):

            st.toast(
                "Scroll down to compare Free and Pro."
            )


    st.caption(
        "✓ Free to start  •  ✓ No payment required for trial  •  ✓ Upgrade anytime"
    )


with hero_right:

    with st.container(
        border=True
    ):

        st.caption(
            "YOUR CAREER INTELLIGENCE"
        )

        st.markdown(
            "### One dashboard. A clearer career direction."
        )

        preview1, preview2 = st.columns(2)


        with preview1:

            st.metric(
                "Market Fit",
                "72%",
                "Role alignment",
            )

            st.metric(
                "JD Match",
                "81%",
                "Target opportunity",
            )


        with preview2:

            st.metric(
                "Skill Priority",
                "5",
                "Critical gaps",
            )

            st.metric(
                "Roadmap",
                "90 Days",
                "Structured plan",
            )


        st.divider()

        st.markdown(
            "**🎙️ Interview Readiness**"
        )

        st.progress(
            0.68,
            text="68% preparation progress",
        )

        st.caption(
            "Example preview. Your actual results are generated from your profile."
        )


# ============================================================
# VALUE STRIP
# ============================================================

st.write("")
st.write("")

value1, value2, value3, value4 = st.columns(4)


with value1:

    with st.container(border=True):

        st.metric(
            "Specialist Agents",
            "8",
        )

        st.caption(
            "Purpose-built career workflows"
        )


with value2:

    with st.container(border=True):

        st.metric(
            "Market Skill Records",
            "368",
        )

        st.caption(
            "CareerLens intelligence dataset"
        )


with value3:

    with st.container(border=True):

        st.metric(
            "Interview Questions",
            "60",
        )

        st.caption(
            "Personalized across 6 categories"
        )


with value4:

    with st.container(border=True):

        st.metric(
            "Career Roadmap",
            "90 Days",
        )

        st.caption(
            "From learning to portfolio evidence"
        )


# ============================================================
# PROBLEM / VALUE
# ============================================================

st.divider()

st.caption(
    "WHY CAREERLENS"
)

st.header(
    "Your resume tells your past. CareerLens helps plan what comes next."
)

st.write(
    """
Most career tools solve one problem at a time. CareerLens connects
your resume, target role, market skill demand, job descriptions,
learning priorities and interview preparation into one continuous
career-intelligence journey.
"""
)


why1, why2, why3 = st.columns(3)


with why1:

    with st.container(border=True):

        st.markdown(
            "### 🔍 Understand"
        )

        st.write(
            """
See what your profile currently communicates and how well
your skills align with your target role.
"""
        )


with why2:

    with st.container(border=True):

        st.markdown(
            "### 🎯 Prioritize"
        )

        st.write(
            """
Identify the gaps that matter most instead of randomly
learning every skill mentioned online.
"""
        )


with why3:

    with st.container(border=True):

        st.markdown(
            "### 🚀 Improve"
        )

        st.write(
            """
Turn insights into resume improvements, projects,
learning actions and interview preparation.
"""
        )


# ============================================================
# FEATURES
# ============================================================

st.divider()

st.caption(
    "CAREERLENS TOOLKIT"
)

st.header(
    "Everything you need from profile analysis to interview readiness."
)

st.write(
    "Start with free career intelligence and unlock advanced tools when you need them."
)


features = [
    (
        "📄",
        "Resume Analyzer",
        "Understand your resume, extracted skills, experience and market fit.",
        "FREE",
    ),
    (
        "📊",
        "Skill Intelligence",
        "Explore role-specific skill demand and identify your most important gaps.",
        "FREE",
    ),
    (
        "🎯",
        "JD Match",
        "Compare your profile against a job description and uncover missing requirements.",
        "1 FREE TRIAL",
    ),
    (
        "✨",
        "AI Resume Studio",
        "Create role-targeted resume versions grounded in your real experience.",
        "PRO",
    ),
    (
        "🗺️",
        "Career Roadmap",
        "Build a detailed 30/60/90-day development plan with practical evidence.",
        "PRO",
    ),
    (
        "🎙️",
        "Interview Coach",
        "Prepare with 60 personalized interview questions across six categories.",
        "PRO",
    ),
    (
        "🤖",
        "AI Career Assistant",
        "Ask questions using your resume, fit score, gaps and roadmap as context.",
        "PRO",
    ),
    (
        "🧠",
        "Agent Activity",
        "See how CareerLens specialist agents process your career workflows.",
        "FREE",
    ),
]


for row_start in range(
    0,
    len(features),
    4,
):

    cols = st.columns(
        4,
        gap="medium",
    )

    current_row = features[
        row_start:row_start + 4
    ]


    for col, feature in zip(
        cols,
        current_row,
    ):

        icon, name, description, access = feature


        with col:

            with st.container(
                border=True
            ):

                st.markdown(
                    f"## {icon}"
                )

                st.markdown(
                    f"### {name}"
                )

                st.write(
                    description
                )

                if access == "PRO":

                    st.info(
                        "💎 PRO"
                    )

                elif access == "1 FREE TRIAL":

                    st.warning(
                        "🎁 1 FREE TRIAL"
                    )

                else:

                    st.success(
                        "✓ FREE"
                    )


# ============================================================
# HOW IT WORKS
# ============================================================

st.divider()

st.caption(
    "HOW IT WORKS"
)

st.header(
    "Four steps from resume to career action."
)


steps = [
    (
        "1",
        "📄 Upload",
        "Upload your resume and select the role you want to target.",
    ),
    (
        "2",
        "📊 Analyze",
        "CareerLens measures market fit and identifies your matched and missing skills.",
    ),
    (
        "3",
        "🛠️ Improve",
        "Strengthen your resume, close priority gaps and build practical evidence.",
    ),
    (
        "4",
        "🎙️ Prepare",
        "Follow your roadmap and practice personalized interview questions.",
    ),
]


step_cols = st.columns(
    4,
    gap="medium",
)


for col, step in zip(
    step_cols,
    steps,
):

    number, title, description = step


    with col:

        with st.container(
            border=True
        ):

            st.caption(
                f"STEP {number}"
            )

            st.markdown(
                f"### {title}"
            )

            st.write(
                description
            )


# ============================================================
# ROLE INTELLIGENCE
# ============================================================

st.divider()

st.caption(
    "ROLE INTELLIGENCE"
)

st.header(
    f"Career intelligence for {len(SUPPORTED_ROLES)} target roles."
)

st.write(
    "Choose a role and CareerLens adapts market skills, gap analysis and career recommendations."
)


for start in range(
    0,
    len(SUPPORTED_ROLES),
    4,
):

    cols = st.columns(4)

    roles = SUPPORTED_ROLES[
        start:start + 4
    ]


    for col, role in zip(
        cols,
        roles,
    ):

        with col:

            with st.container(
                border=True
            ):

                st.markdown(
                    f"🎯 **{role}**"
                )


# ============================================================
# FREE VS PRO
# ============================================================

st.divider()

st.caption(
    "SIMPLE PLANS"
)

st.header(
    "Try CareerLens free. Upgrade when you're ready to go deeper."
)

st.write(
    """
You should be able to experience the product before paying.
CareerLens Free provides core analysis and selected trials.
CareerLens Pro unlocks the complete preparation suite.
"""
)


free_col, pro_col = st.columns(
    2,
    gap="large",
)


with free_col:

    with st.container(
        border=True
    ):

        st.caption(
            "START HERE"
        )

        st.markdown(
            "## 🆓 CareerLens Free"
        )

        st.markdown(
            "# ₹0"
        )

        st.caption(
            "No payment required."
        )

        st.divider()

        st.markdown(
            """
**Included**

✓ 2 Resume Analyses

✓ Market Fit Score

✓ Basic Skill Intelligence

✓ 1 JD Match Trial

✓ Agent Activity

✓ CareerLens profile

**Premium features remain locked**

🔒 AI Resume Studio

🔒 Full Career Roadmap

🔒 60-Question Interview Coach

🔒 Unlimited AI Career Assistant
"""
        )

        if st.button(
            "Create Free Account",
            use_container_width=True,
            key="pricing_free",
        ):

            st.switch_page(
                "pages/0_Login.py"
            )


with pro_col:

    with st.container(
        border=True
    ):

        st.caption(
            "COMPLETE EXPERIENCE"
        )

        st.markdown(
            "## 💎 CareerLens Pro"
        )

        st.markdown(
            "# Premium"
        )

        st.caption(
            "For users actively preparing for their target role."
        )

        st.divider()

        st.markdown(
            """
**Everything in Free, plus**

✓ Unlimited Resume Analysis

✓ Full JD Matching

✓ AI Resume Studio

✓ Resume Generation & Downloads

✓ Detailed 30/60/90-Day Roadmap

✓ 60 Personalized Interview Questions

✓ AI Career Assistant

✓ Complete Skill Intelligence

✓ Full career-preparation workflow
"""
        )

        if st.button(
            "Unlock CareerLens Pro →",
            type="primary",
            use_container_width=True,
            key="pricing_pro",
        ):

            if st.session_state.authenticated:

                st.info(
                    "CareerLens Pro payment setup will be connected next."
                )

            else:

                st.switch_page(
                    "pages/0_Login.py"
                )


# ============================================================
# MULTI-AGENT TECHNOLOGY
# ============================================================

st.divider()

tech_left, tech_right = st.columns(
    [1, 1],
    gap="large",
)


with tech_left:

    st.caption(
        "POWERED BY MULTI-AGENT AI"
    )

    st.header(
        "Different career problems deserve different specialists."
    )

    st.write(
        """
CareerLens routes career tasks to specialized workflow agents.
Resume analysis, market intelligence, JD matching, resume optimization,
roadmap creation and interview preparation are handled independently
while sharing the same candidate context.
"""
    )

    st.caption(
        "Users get one seamless experience while CareerLens manages the workflow behind the scenes."
    )


with tech_right:

    agents = [
        "🧠 Coordinator Agent",
        "📄 Resume Intelligence",
        "📊 Market Intelligence",
        "🎯 JD Match Agent",
        "✍️ Resume Optimization",
        "🗺️ Career Roadmap",
        "🎙️ Interview Coach",
        "🛡️ Verification Agent",
    ]


    agent1, agent2 = st.columns(2)


    for index, agent in enumerate(
        agents
    ):

        target_col = (
            agent1
            if index % 2 == 0
            else agent2
        )


        with target_col:

            with st.container(
                border=True
            ):

                st.markdown(
                    f"**{agent}**"
                )


# ============================================================
# FINAL CTA
# ============================================================

st.divider()

final_left, final_center, final_right = st.columns(
    [1, 2.5, 1]
)


with final_center:

    with st.container(
        border=True
    ):

        st.caption(
            "START YOUR CAREERLENS JOURNEY"
        )

        st.markdown(
            "## 🎯 Your next career move should be informed, not guessed."
        )

        st.write(
            """
Create your free account, analyze your resume and discover
the highest-priority actions for your target role.
"""
        )


        if st.button(
            "Get Started with CareerLens Free →",
            type="primary",
            use_container_width=True,
            key="final_cta",
        ):

            if st.session_state.authenticated:

                st.switch_page(
                    "pages/1_Resume_Analyzer.py"
                )

            else:

                st.switch_page(
                    "pages/0_Login.py"
                )


# ============================================================
# FOOTER
# ============================================================

st.divider()

footer1, footer2, footer3 = st.columns(
    [1.5, 1, 1]
)


with footer1:

    st.markdown(
        "### 🎯 CareerLens AI"
    )

    st.caption(
        "Career Intelligence Platform"
    )

    st.caption(
        "Understand your fit. Build your edge."
    )


with footer2:

    st.markdown(
        "**Product**"
    )

    st.caption(
        "Resume Intelligence"
    )

    st.caption(
        "Skill Intelligence"
    )

    st.caption(
        "Career Preparation"
    )


with footer3:

    st.markdown(
        "**Technology**"
    )

    st.caption(
        "LangGraph"
    )

    st.caption(
        "Streamlit"
    )

    st.caption(
        "Generative AI"
    )


st.write("")

st.caption(
    "CareerLens market intelligence in this academic project may include "
    "project-curated assumptions and should not be interpreted as live "
    "labor-market statistics."
)