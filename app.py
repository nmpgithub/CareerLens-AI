"""
CareerLens AI — public landing page.

Layout and styles come from core/ui_components.py (inject_css("landing")).
Widget keys, session-state names and page targets are part of the app's
behaviour: keep them unchanged when editing the copy or layout.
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
    page_icon=":material/center_focus_strong:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from core.extended_roles import SUPPORTED_ROLES
from core.ui_components import LOGO_MARK, icon, inject_css, pill


# ============================================================
# SESSION DEFAULTS
# ============================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


inject_css("landing")


# ============================================================
# CONTENT
# Product facts mirror core/auth_service.py (FREE_LIMITS, PRO_PLANS)
# and the Plans page.
# ============================================================

STEPS = [
    ("Upload", "Upload your resume and pick the role you are aiming for."),
    ("Analyse", "CareerLens scores your market fit and sorts your skills into matched and missing."),
    ("Improve", "Rework your resume, close the priority gaps and build evidence through projects."),
    ("Prepare", "Follow your roadmap and practise interview questions written from your profile."),
]

TOOLS = [
    ("file-text", "Resume Analyzer",
     "Extracts your skills and experience and scores your fit for the role.",
     "2 analyses free, unlimited on Pro", False),
    ("bar-chart", "Skill Intelligence",
     "Shows which skills the role asks for most and where you fall short.",
     "Included free", True),
    ("target", "JD Match",
     "Compares your profile with a job description and lists the missing requirements.",
     "1 match free, unlimited on Pro", False),
    ("pen", "AI Resume Studio",
     "Writes role-targeted resume versions grounded in your real experience.",
     "1 version free, unlimited on Pro", False),
    ("map", "Career Roadmap",
     "Builds a 30/60/90-day plan of skills, projects and evidence to collect.",
     "1 roadmap free, unlimited on Pro", False),
    ("mic", "Interview Coach",
     "Prepares 60 interview questions across six categories, written from your profile.",
     "10 questions free, all 60 on Pro", False),
    ("message", "AI Career Assistant",
     "Answers career questions using your resume, fit score, gaps and roadmap.",
     "5 messages free, unlimited on Pro", False),
    ("activity", "Agent Activity",
     "Shows each specialist agent's step as it works through your request.",
     "Included free", True),
]

FREE_FEATURES = [
    "2 resume analyses",
    "1 JD match",
    "1 AI resume optimisation",
    "1 career roadmap",
    "10 personalised interview questions",
    "5 AI Career Assistant messages",
    "Basic Skill Intelligence and Agent Activity",
]

PRO_FEATURES = [
    "Unlimited resume analysis and JD matching",
    "AI Resume Studio with resume downloads",
    "Detailed 30/60/90-day career roadmaps",
    "All 60 personalised interview questions",
    "Unlimited AI Career Assistant",
    "Complete Skill Intelligence",
]

AGENTS = [
    ("bot", "Coordinator"),
    ("file-text", "Resume Intelligence"),
    ("bar-chart", "Market Intelligence"),
    ("target", "JD Match"),
    ("pen", "Resume Optimisation"),
    ("map", "Career Roadmap"),
    ("mic", "Interview Coach"),
    ("shield", "Verification"),
]


def check_list(items):
    rows = "".join(f"<li>{icon('check', 18, 2)}<span>{item}</span></li>" for item in items)
    return f'<ul class="lp-list">{rows}</ul>'


# ============================================================
# NAVBAR
# ============================================================

with st.container(key="lp_nav"):

    brand_col, links_col, sign_col, start_col = st.columns(
        [3, 3.6, 1.15, 1.75],
        vertical_alignment="center",
    )

    with brand_col:
        st.html(
            f'<div class="lp lp-brand">{LOGO_MARK}'
            '<span class="lp-brand-name">CareerLens AI</span></div>'
        )

    with links_col:
        st.html(
            '<nav class="lp lp-links" aria-label="Page sections">'
            '<a href="#tools">Tools</a><a href="#roles">Roles</a>'
            '<a href="#plans">Plans</a></nav>'
        )

    with sign_col:

        if st.session_state.authenticated:

            if st.button(
                "Dashboard",
                width="stretch",
                key="nav_dashboard",
            ):

                st.switch_page(
                    "pages/1_Resume_Analyzer.py"
                )

        else:

            if st.button(
                "Sign in",
                width="stretch",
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

            with st.container(key="lp_plan_status"):
                st.html(
                    f'<div class="lp">{pill(str(user.get("plan", "Free")) + " plan", "green")}</div>'
                )

        else:

            if st.button(
                "Get started free",
                type="primary",
                width="stretch",
                key="nav_start",
            ):

                st.switch_page(
                    "pages/0_Login.py"
                )


# ============================================================
# HERO
# ============================================================

with st.container(key="lp_hero"):

    hero_left, hero_right = st.columns(
        [1, 1.05],
        gap="large",
        vertical_alignment="center",
    )

    with hero_left:

        st.html(
            """
            <div class="lp">
                <h1 class="lp-h1">Know where you stand. Know what to improve.</h1>
                <p class="lp-lede">Upload your resume, pick one of 12 business roles,
                and get your market-fit score, the skill gaps that matter and a
                90-day plan to interview-ready.</p>
            </div>
            """
        )

        with st.container(key="lp_start"):

            hero_btn1, hero_btn2 = st.columns(
                [1.2, 1],
                gap="small",
            )

            with hero_btn1:

                if st.button(
                    "Analyse my resume",
                    type="primary",
                    width="stretch",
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
                    "Compare Free and Pro",
                    width="stretch",
                    key="hero_pro",
                ):

                    st.toast(
                        "Scroll down to compare Free and Pro."
                    )

            st.html(
                f'<p class="lp lp-fine">{icon("check-circle", 18)}'
                "Free account · 2 analyses · no payment needed</p>"
            )

    with hero_right:

        st.html(
            f"""
            <figure class="lp lp-shot-fig">
                <div class="lp-shot">
                    <div class="lp-shot-bar"><i></i><i></i><i></i>
                        <span class="lp-shot-url">Sample screen · illustrative data</span></div>
                    <div class="lp-app">
                        <div class="lp-side" aria-hidden="true">
                            <div class="lp-side-brand">{LOGO_MARK}CareerLens AI</div>
                            <span>Dashboard</span>
                            <span class="on">Resume Analyzer</span>
                            <span>JD Match</span>
                            <span>Skill Intelligence</span>
                            <span>AI Resume Studio</span>
                            <span>Career Roadmap</span>
                            <span>Interview Coach</span>
                        </div>
                        <div class="lp-pane">
                            <div class="lp-pane-head">
                                <span class="lp-pane-title">Resume Analyzer</span>
                                <span class="lp-pane-role">Business Analyst</span>
                            </div>
                            <div class="lp-fit">
                                <span class="lp-fit-num">72%</span>
                                <p class="lp-fit-text"><b>Strong Fit</b>5 priority gaps to close for this role.</p>
                            </div>
                            <p class="lp-sub">Matched skills</p>
                            <div class="lp-pills">
                                {pill("Communication", "green")}{pill("Agile", "green")}
                                {pill("Excel", "green")}{pill("Reporting", "green")}
                            </div>
                            <p class="lp-sub">Priority gaps · share of job descriptions asking for it</p>
                            <table class="lp-gaps">
                                <tr><td>Requirements Gathering</td><td class="b"><span class="lp-bar"><i style="width:40%"></i></span></td><td class="n">40%</td></tr>
                                <tr><td>Use Case Development</td><td class="b"><span class="lp-bar"><i style="width:32%"></i></span></td><td class="n">32%</td></tr>
                                <tr><td>Process Optimization</td><td class="b"><span class="lp-bar"><i style="width:26%"></i></span></td><td class="n">26%</td></tr>
                            </table>
                            <p class="lp-shot-note">Illustrative figures for a sample resume.</p>
                        </div>
                    </div>
                </div>
            </figure>
            """
        )


# ============================================================
# HOW IT WORKS
# ============================================================

with st.container(key="lp_steps"):

    steps_html = "".join(
        f'<li class="lp-step"><span class="lp-step-n">{n}</span>'
        f"<h3>{title}</h3><p>{text}</p></li>"
        for n, (title, text) in enumerate(STEPS, start=1)
    )
    st.html(
        f"""
        <section class="lp lp-band">
            <div class="lp-section-head">
                <h2 class="lp-h2">Four steps from resume to interview.</h2>
                <p class="lp-section-sub">Your resume and target role become one profile
                that every CareerLens tool reads, so each step builds on the last.</p>
            </div>
            <ol class="lp-steps">{steps_html}</ol>
        </section>
        """
    )


# ============================================================
# TOOLS
# ============================================================

with st.container(key="lp_tools"):

    tools_html = "".join(
        f"""
        <div class="lp-tool">
            <span class="lp-tool-icon">{icon(icon_name, 20)}</span>
            <div>
                <h3>{name}</h3>
                <p>{text}<span class="lp-tool-quota">{quota}</span></p>
            </div>
            {pill("Free", "green") if always_free else pill("Free trial")}
        </div>
        """
        for icon_name, name, text, quota, always_free in TOOLS
    )
    st.html(
        f"""
        <section class="lp" id="tools">
            <div class="lp-section-head lp-anchor">
                <h2 class="lp-h2">Eight tools. One profile.</h2>
                <p class="lp-section-sub">Start with free analysis and try every tool once.
                Upgrade when you are ready to go deeper.</p>
            </div>
            <div class="lp-tools">{tools_html}</div>
        </section>
        """
    )


# ============================================================
# ROLES
# ============================================================

with st.container(key="lp_roles"):

    roles_html = "".join(
        f'<div class="lp-role">{icon("target", 18)}<span>{role}</span></div>'
        for role in SUPPORTED_ROLES
    )
    st.html(
        f"""
        <section class="lp" id="roles">
            <div class="lp-section-head lp-anchor">
                <h2 class="lp-h2">Built for {len(SUPPORTED_ROLES)} business roles.</h2>
                <p class="lp-section-sub">Pick the role you are aiming for. Skill demand,
                gap analysis and recommendations adapt to it.</p>
            </div>
            <div class="lp-roles">{roles_html}</div>
        </section>
        """
    )


# ============================================================
# FREE VS PRO
# ============================================================

with st.container(key="lp_plans"):

    st.html(
        """
        <div class="lp lp-section-head lp-anchor" id="plans">
            <h2 class="lp-h2">Start free. Upgrade when you are ready.</h2>
            <p class="lp-section-sub">Free covers the core analysis and one try of every tool.
            Pro removes the limits for 30, 60 or 90 days.</p>
        </div>
        """
    )

    free_col, pro_col = st.columns(
        2,
        gap="large",
    )

    with free_col:

        with st.container(key="lp_plan_free"):

            st.html(
                f"""
                <div class="lp">
                    <p class="lp-plan-name">CareerLens Free</p>
                    <p class="lp-price">₹0</p>
                    <p class="lp-plan-note">Explore CareerLens before you pay anything.</p>
                    {check_list(FREE_FEATURES)}
                </div>
                """
            )

            if st.button(
                "Open your account" if st.session_state.authenticated else "Create free account",
                width="stretch",
                key="pricing_free",
            ):

                st.switch_page(
                    "pages/0_Login.py"
                )

    with pro_col:

        with st.container(key="lp_plan_pro"):

            st.html(
                f"""
                <div class="lp">
                    <p class="lp-plan-name">CareerLens Pro {pill("Full access")}</p>
                    <p class="lp-price">₹149<small>for 30 days</small></p>
                    <div class="lp-terms">
                        <span class="lp-term"><b>₹249</b> for 60 days</span>
                        <span class="lp-term"><b>₹349</b> for 90 days</span>
                    </div>
                    {check_list(PRO_FEATURES)}
                </div>
                """
            )

            if st.button(
                "Unlock CareerLens Pro",
                type="primary",
                width="stretch",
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

            st.html(
                '<p class="lp lp-pay-note">Paid once by UPI for the period you choose.</p>'
            )


# ============================================================
# MULTI-AGENT TECHNOLOGY
# ============================================================

with st.container(key="lp_agents"):

    tech_left, tech_right = st.columns(
        [1, 1.1],
        gap="large",
    )

    with tech_left:

        st.html(
            """
            <div class="lp lp-section-head">
                <h2 class="lp-h2">Different career problems get different specialists.</h2>
                <p class="lp-section-sub">CareerLens routes each task to a specialist agent.
                They work independently but share your profile, and a verification agent
                checks generated resumes and job matches against what your resume says.</p>
            </div>
            """
        )

    with tech_right:

        agents_html = "".join(
            f'<div class="lp-agent">{icon(icon_name, 20)}<span>{name}</span></div>'
            for icon_name, name in AGENTS
        )
        st.html(f'<div class="lp lp-agents">{agents_html}</div>')


# ============================================================
# FINAL CTA
# ============================================================

with st.container(key="lp_final"):

    st.html(
        """
        <div class="lp">
            <h2 class="lp-final-h">Your next career move should be informed, not guessed.</h2>
            <p class="lp-final-p">Create your free account, analyse your resume and see the
            highest-priority actions for your target role.</p>
        </div>
        """
    )

    if st.button(
        "Get started with CareerLens Free",
        type="primary",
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

st.html(
    f"""
    <div class="lp lp-footer" role="contentinfo">
        <div>
            <div class="lp-footer-brand">{LOGO_MARK}CareerLens AI</div>
            <p class="lp-footer-tag">Understand your fit. Build your edge.</p>
        </div>
        <div>
            <h4>Product</h4>
            <ul><li><a href="#tools">Tools</a></li><li><a href="#roles">Roles</a></li>
            <li><a href="#plans">Plans</a></li></ul>
        </div>
        <div>
            <h4>Technology</h4>
            <ul><li>LangGraph</li><li>Streamlit</li><li>Generative AI</li></ul>
        </div>
    </div>
    <p class="lp lp-disclaimer">CareerLens market intelligence in this academic project may
    include project-curated assumptions and should not be interpreted as live labour-market
    statistics.</p>
    """
)
