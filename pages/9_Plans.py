"""
CareerLens AI — Plans & Upgrade
Free vs Pro subscription plans.
"""

import os
import sys
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Plans | CareerLens AI",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core.auth_service import (
    get_user_by_id,
    get_all_feature_usage,
    get_subscription_status,
)


# ============================================================
# AUTH CHECK
# ============================================================

if (
    not st.session_state.get("authenticated")
    or not st.session_state.get("user")
):
    st.warning(
        "Please sign in to view CareerLens plans."
    )

    if st.button(
        "Sign In →",
        type="primary",
    ):
        st.switch_page(
            "pages/0_Login.py"
        )

    st.stop()


# ============================================================
# USER
# ============================================================

session_user = st.session_state["user"]

user = get_user_by_id(
    session_user["id"]
)

if not user:
    st.session_state.authenticated = False
    st.session_state.user = None

    st.switch_page(
        "pages/0_Login.py"
    )

    st.stop()


is_pro = (
    user["plan"] == "Pro"
)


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
        min-height: 48px;
        border-radius: 12px;
        font-weight: 700;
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
        border-radius: 18px !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HEADER
# ============================================================

header_left, header_right = st.columns(
    [5, 1]
)

with header_left:

    st.caption(
        "CAREERLENS PLANS"
    )

    st.title(
        "Choose the plan that fits your career journey."
    )

    st.write(
        "Start free, explore CareerLens, and upgrade only "
        "when you need unlimited access to the complete toolkit."
    )


with header_right:

    if st.button(
        "← Dashboard",
        use_container_width=True,
    ):
        st.switch_page(
            "pages/0_Dashboard.py"
        )


# ============================================================
# CURRENT PLAN
# ============================================================

st.write("")

if is_pro:

    subscription = get_subscription_status(
        user["id"]
    )

    st.success(
        f"💎 You currently have "
        f"{subscription['plan_name']} — "
        f"{subscription['days_remaining']} days remaining."
    )

else:

    st.info(
        "🆓 You are currently using CareerLens Free."
    )


# ============================================================
# FREE VS PRO OVERVIEW
# ============================================================

st.divider()

st.caption(
    "CAREERLENS ACCESS"
)

st.header(
    "Free vs Pro"
)


free_col, pro_col = st.columns(
    2,
    gap="large",
)


# ============================================================
# FREE CARD
# ============================================================

with free_col:

    with st.container(
        border=True
    ):

        st.caption(
            "START FREE"
        )

        st.markdown(
            "## 🆓 CareerLens Free"
        )

        st.markdown(
            "# ₹0"
        )

        st.write(
            "Explore CareerLens before upgrading."
        )

        st.divider()

        st.markdown(
            """
### Included

✓ **2 Resume Analyses**

✓ **1 JD Match**

✓ **1 AI Resume Optimization**

✓ **1 Career Roadmap**

✓ **10 Personalized Interview Questions**

✓ **5 AI Career Assistant Messages**

✓ **Basic Skill Intelligence**

✓ **Agent Activity**

✓ **CareerLens User Profile**
"""
        )

        st.divider()

        if not is_pro:

            st.success(
                "✓ Your Current Plan"
            )

        else:

            st.caption(
                "CareerLens Free"
            )


# ============================================================
# PRO CARD
# ============================================================

with pro_col:

    with st.container(
        border=True
    ):

        st.caption(
            "COMPLETE CAREER PREPARATION"
        )

        st.markdown(
            "## 💎 CareerLens Pro"
        )

        st.markdown(
            "# Unlimited Access"
        )

        st.write(
            "Unlock every CareerLens service during "
            "your active Pro subscription."
        )

        st.divider()

        st.markdown(
            """
### Everything in Free, plus

✓ **Unlimited Resume Analysis**

✓ **Unlimited JD Matching**

✓ **Unlimited AI Resume Studio**

✓ **Resume Generation & Downloads**

✓ **Unlimited Career Roadmaps**

✓ **Full 60-Question Interview Coach**

✓ **Unlimited AI Career Assistant**

✓ **Complete Skill Intelligence**

✓ **Full Career Preparation Workflow**

✓ **No Free-Tier Usage Locks**
"""
        )

        st.divider()

        if is_pro:

            st.success(
                "💎 Your Current Plan"
            )

        else:

            if st.button(
                "View Pro Plans →",
                type="primary",
                use_container_width=True,
                key="view_pro_plans",
            ):

                st.session_state[
                    "show_pro_plans"
                ] = True

                st.rerun()


# ============================================================
# ACTUAL PRO PRICING
# ============================================================

if (
    not is_pro
    and st.session_state.get(
        "show_pro_plans",
        False,
    )
):

    st.divider()

    st.caption(
        "CHOOSE YOUR PRO PLAN"
    )

    st.header(
        "CareerLens Pro Pricing"
    )

    st.write(
        "All three plans include the same complete CareerLens Pro "
        "features. Choose how long you want unlimited access."
    )


    plan1, plan2, plan3 = st.columns(
        3,
        gap="large",
    )


    # --------------------------------------------------------
    # 1 MONTH
    # --------------------------------------------------------

    with plan1:

        with st.container(
            border=True
        ):

            st.caption(
                "FLEXIBLE"
            )

            st.markdown(
                "## 💎 1 Month"
            )

            st.markdown(
                "# ₹149"
            )

            st.caption(
                "30 days of CareerLens Pro"
            )

            st.divider()

            st.markdown(
                """
✓ All Pro features

✓ Unlimited Resume Analysis

✓ Unlimited JD Match

✓ AI Resume Studio

✓ Career Roadmaps

✓ Full Interview Coach

✓ AI Career Assistant

✓ **30 days access**
"""
            )

            if st.button(
                "Choose ₹149 Plan →",
                type="primary",
                use_container_width=True,
                key="select_30",
            ):

                st.session_state[
                    "selected_plan"
                ] = "pro_1_month"

                st.session_state[
                    "selected_plan_name"
                ] = "CareerLens Pro - 1 Month"

                st.session_state[
                    "selected_plan_price"
                ] = 149

                st.session_state[
                    "selected_plan_days"
                ] = 30

                st.switch_page(
                    "pages/10_Payment.py"
                )


    # --------------------------------------------------------
    # 2 MONTHS
    # --------------------------------------------------------

    with plan2:

        with st.container(
            border=True
        ):

            st.caption(
                "POPULAR"
            )

            st.markdown(
                "## 💎 2 Months"
            )

            st.markdown(
                "# ₹249"
            )

            st.caption(
                "60 days of CareerLens Pro"
            )

            st.divider()

            st.markdown(
                """
✓ All Pro features

✓ Unlimited Resume Analysis

✓ Unlimited JD Match

✓ AI Resume Studio

✓ Career Roadmaps

✓ Full Interview Coach

✓ AI Career Assistant

✓ **60 days access**
"""
            )

            if st.button(
                "Choose ₹249 Plan →",
                type="primary",
                use_container_width=True,
                key="select_60",
            ):

                st.session_state[
                    "selected_plan"
                ] = "pro_2_months"

                st.session_state[
                    "selected_plan_name"
                ] = "CareerLens Pro - 2 Months"

                st.session_state[
                    "selected_plan_price"
                ] = 249

                st.session_state[
                    "selected_plan_days"
                ] = 60

                st.switch_page(
                    "pages/10_Payment.py"
                )


    # --------------------------------------------------------
    # 3 MONTHS
    # --------------------------------------------------------

    with plan3:

        with st.container(
            border=True
        ):

            st.caption(
                "BEST VALUE"
            )

            st.markdown(
                "## 💎 3 Months"
            )

            st.markdown(
                "# ₹349"
            )

            st.caption(
                "90 days of CareerLens Pro"
            )

            st.divider()

            st.markdown(
                """
✓ All Pro features

✓ Unlimited Resume Analysis

✓ Unlimited JD Match

✓ AI Resume Studio

✓ Career Roadmaps

✓ Full Interview Coach

✓ AI Career Assistant

✓ **90 days access**
"""
            )

            if st.button(
                "Choose ₹349 Plan →",
                type="primary",
                use_container_width=True,
                key="select_90",
            ):

                st.session_state[
                    "selected_plan"
                ] = "pro_3_months"

                st.session_state[
                    "selected_plan_name"
                ] = "CareerLens Pro - 3 Months"

                st.session_state[
                    "selected_plan_price"
                ] = 349

                st.session_state[
                    "selected_plan_days"
                ] = 90

                st.switch_page(
                    "pages/10_Payment.py"
                )


    st.write("")

    if st.button(
        "← Hide Pro Plans",
        use_container_width=True,
        key="hide_pro_plans",
    ):

        st.session_state[
            "show_pro_plans"
        ] = False

        st.rerun()


# ============================================================
# FEATURE COMPARISON
# ============================================================

st.divider()

st.caption(
    "COMPARE ACCESS"
)

st.header(
    "What changes when you upgrade?"
)


comparison = [
    (
        "📄 Resume Analyzer",
        "2 analyses",
        "Unlimited",
    ),
    (
        "🎯 JD Match",
        "1 match",
        "Unlimited",
    ),
    (
        "✨ AI Resume Studio",
        "1 optimization",
        "Unlimited",
    ),
    (
        "🗺️ Career Roadmap",
        "1 roadmap",
        "Unlimited",
    ),
    (
        "🎙️ Interview Coach",
        "10 questions",
        "Full 60-question preparation",
    ),
    (
        "🤖 AI Career Assistant",
        "5 messages",
        "Unlimited",
    ),
    (
        "📊 Skill Intelligence",
        "Basic",
        "Complete",
    ),
    (
        "🧠 Agent Activity",
        "Included",
        "Included",
    ),
]


for (
    feature,
    free_access,
    pro_access,
) in comparison:

    c1, c2, c3 = st.columns(
        [2, 1.5, 1.5]
    )

    with c1:

        st.markdown(
            f"**{feature}**"
        )

    with c2:

        st.write(
            free_access
        )

    with c3:

        st.write(
            f"💎 {pro_access}"
        )

    st.divider()


# ============================================================
# CURRENT FREE USAGE
# ============================================================

if not is_pro:

    st.caption(
        "YOUR CURRENT USAGE"
    )

    st.header(
        "Your CareerLens Free credits"
    )


    usage = get_all_feature_usage(
        user["id"]
    )


    features_to_show = [
        (
            "📄 Resume Analyzer",
            "resume_analyzer",
        ),
        (
            "🎯 JD Match",
            "jd_match",
        ),
        (
            "✨ AI Resume Studio",
            "resume_studio",
        ),
        (
            "🗺️ Career Roadmap",
            "career_roadmap",
        ),
        (
            "🎙️ Interview Coach",
            "interview_coach",
        ),
        (
            "🤖 Career Assistant",
            "career_assistant",
        ),
    ]


    usage_cols = st.columns(
        3
    )


    for index, (
        name,
        key,
    ) in enumerate(
        features_to_show
    ):

        status = usage[key]

        with usage_cols[
            index % 3
        ]:

            with st.container(
                border=True
            ):

                st.markdown(
                    f"### {name}"
                )

                st.metric(
                    "Remaining",
                    (
                        f"{status['remaining']} / "
                        f"{status['limit']}"
                    ),
                )


# ============================================================
# FINAL CTA
# ============================================================

if not is_pro:

    st.divider()

    st.caption(
        "CAREERLENS PRO"
    )

    st.header(
        "Prepare without Free-plan limits."
    )

    st.write(
        "Choose 30, 60 or 90 days of complete CareerLens Pro access."
    )

    if st.button(
        "💎 View Pro Pricing",
        type="primary",
        use_container_width=True,
        key="bottom_show_plans",
    ):

        st.session_state[
            "show_pro_plans"
        ] = True

        st.rerun()