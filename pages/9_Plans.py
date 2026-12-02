"""
CareerLens AI — Plans & Upgrade
Free vs Pro subscription plans.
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
    page_title="Plans | CareerLens AI",
    page_icon=":material/workspace_premium:",
    layout="wide",
    initial_sidebar_state="auto",
)

from core.auth_service import (
    get_user_by_id,
    get_all_feature_usage,
    get_subscription_status,
)
from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    notice,
    pill,
    check_list,
)

inject_css()
sidebar_branding()


# ============================================================
# PLAN CONTENT AND MARKUP
# ============================================================

FREE_FEATURES = [
    "2 resume analyses",
    "1 JD Match",
    "1 AI resume optimization",
    "1 career roadmap",
    "10 personalized interview questions",
    "5 AI Career Assistant messages",
    "Basic Skill Intelligence",
    "Agent Activity",
    "CareerLens user profile",
]

PRO_FEATURES = [
    "Unlimited resume analysis",
    "Unlimited JD matching",
    "Unlimited AI Resume Studio",
    "Resume generation & downloads",
    "Unlimited career roadmaps",
    "Full 60-question Interview Coach",
    "Unlimited AI Career Assistant",
    "Complete Skill Intelligence",
    "Full career preparation workflow",
    "No Free-tier usage locks",
]

PRO_PLAN_FEATURES = [
    "All Pro features",
    "Unlimited resume analysis",
    "Unlimited JD Match",
    "AI Resume Studio",
    "Career roadmaps",
    "Full Interview Coach",
    "AI Career Assistant",
]


def plan_card(label, status, value, note, features, list_title="", tone=""):
    """HTML for one plan card. label, status, value and note are trusted
    page copy or pill() output; check_list escapes the features."""
    heading = (
        f'<div class="cl-card-title">{list_title}</div>'
        if list_title else ""
    )
    return (
        f'<div class="cl-card {tone}">'
        '<div class="cl-stack">'
        f'<div class="cl-row">{label}{status}</div>'
        f'<div class="cl-stat-value">{value}</div>'
        f'<div class="cl-card-body">{note}</div>'
        "</div>"
        '<hr class="cl-divider">'
        f"{heading}{check_list(features)}"
        "</div>"
    )


page_header(
    "Plans",
    "Start free, explore CareerLens, and upgrade only when you need "
    "unlimited access to the complete toolkit.",
)


# ============================================================
# AUTH CHECK
# ============================================================

if (
    not st.session_state.get("authenticated")
    or not st.session_state.get("user")
):
    notice(
        "Sign in required",
        "Please sign in to view CareerLens plans.",
        tone="warning",
    )

    if st.button(
        "Sign in",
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
# CURRENT PLAN
# ============================================================

status_col, nav_col = st.columns(
    [4, 1],
    vertical_alignment="center",
)

with nav_col:

    if st.button(
        "Dashboard",
        icon=":material/arrow_back:",
        width="stretch",
    ):
        st.switch_page(
            "pages/0_Dashboard.py"
        )


with status_col:

    if is_pro:

        subscription = get_subscription_status(
            user["id"]
        )

        notice(
            f"You currently have "
            f"{escape(str(subscription['plan_name']))}",
            f"{escape(str(subscription['days_remaining']))} days remaining.",
            tone="success",
        )

    else:

        notice(
            "You are currently using CareerLens Free",
            tone="info",
        )


# ============================================================
# FREE VS PRO OVERVIEW
# ============================================================

section_header(
    "",
    "Free vs Pro",
)


free_col, pro_col = st.columns(
    2,
    gap="large",
)


# ============================================================
# FREE CARD
# ============================================================

with free_col:

    if not is_pro:

        st.html(
            plan_card(
                pill("CareerLens Free", "gray"),
                pill("Your current plan", "green"),
                "₹0",
                "Explore CareerLens before upgrading.",
                FREE_FEATURES,
                list_title="Included",
            )
        )

    else:

        st.html(
            plan_card(
                pill("CareerLens Free", "gray"),
                "",
                "₹0",
                "Explore CareerLens before upgrading.",
                FREE_FEATURES,
                list_title="Included",
            )
        )


# ============================================================
# PRO CARD
# ============================================================

with pro_col:

    if is_pro:

        st.html(
            plan_card(
                pill("CareerLens Pro", "blue"),
                pill("Your current plan", "green"),
                "Unlimited access",
                "Unlock every CareerLens service during "
                "your active Pro subscription.",
                PRO_FEATURES,
                list_title="Everything in Free, plus",
                tone="cl-card-accent",
            )
        )

    else:

        st.html(
            plan_card(
                pill("CareerLens Pro", "blue"),
                "",
                "Unlimited access",
                "Unlock every CareerLens service during "
                "your active Pro subscription.",
                PRO_FEATURES,
                list_title="Everything in Free, plus",
                tone="cl-card-accent",
            )
        )

        # Once pricing is open, the tier buttons below carry the action.
        if st.button(
            "View Pro plans",
            type=(
                "secondary"
                if st.session_state.get("show_pro_plans", False)
                else "primary"
            ),
            width="stretch",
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

    st.html(
        '<hr class="cl-divider">'
    )

    section_header(
        "",
        "CareerLens Pro pricing",
        "All three plans include the same complete CareerLens Pro "
        "features. Choose how long you want unlimited access.",
    )


    plan1, plan2, plan3 = st.columns(
        3,
        gap="large",
    )


    # --------------------------------------------------------
    # 1 MONTH
    # --------------------------------------------------------

    with plan1:

        st.html(
            plan_card(
                '<span class="cl-card-title">1 Month</span>',
                pill("Flexible", "gray"),
                "₹149",
                "30 days of CareerLens Pro",
                PRO_PLAN_FEATURES + ["30 days access"],
            )
        )

        if st.button(
            "Choose ₹149 plan",
            width="stretch",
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

        st.html(
            plan_card(
                '<span class="cl-card-title">2 Months</span>',
                pill("Popular", "blue"),
                "₹249",
                "60 days of CareerLens Pro",
                PRO_PLAN_FEATURES + ["60 days access"],
                tone="cl-card-accent",
            )
        )

        if st.button(
            "Choose ₹249 plan",
            type="primary",
            width="stretch",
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

        st.html(
            plan_card(
                '<span class="cl-card-title">3 Months</span>',
                pill("Best value", "gray"),
                "₹349",
                "90 days of CareerLens Pro",
                PRO_PLAN_FEATURES + ["90 days access"],
            )
        )

        if st.button(
            "Choose ₹349 plan",
            width="stretch",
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


    if st.button(
        "Hide Pro plans",
        icon=":material/expand_less:",
        width="stretch",
        key="hide_pro_plans",
    ):

        st.session_state[
            "show_pro_plans"
        ] = False

        st.rerun()


# ============================================================
# FEATURE COMPARISON
# ============================================================

st.html(
    '<hr class="cl-divider">'
)

section_header(
    "",
    "What changes when you upgrade?",
)


comparison = [
    (
        "Resume Analyzer",
        "2 analyses",
        "Unlimited",
    ),
    (
        "JD Match",
        "1 match",
        "Unlimited",
    ),
    (
        "AI Resume Studio",
        "1 optimization",
        "Unlimited",
    ),
    (
        "Career Roadmap",
        "1 roadmap",
        "Unlimited",
    ),
    (
        "Interview Coach",
        "10 questions",
        "Full 60-question preparation",
    ),
    (
        "AI Career Assistant",
        "5 messages",
        "Unlimited",
    ),
    (
        "Skill Intelligence",
        "Basic",
        "Complete",
    ),
    (
        "Agent Activity",
        "Included",
        "Included",
    ),
]


comparison_rows = (
    '<tr><td><strong class="cl-muted cl-small">Feature</strong></td>'
    '<td><strong class="cl-muted cl-small">Free</strong></td>'
    '<td><strong class="cl-muted cl-small">Pro</strong></td></tr>'
)

for (
    feature,
    free_access,
    pro_access,
) in comparison:

    comparison_rows += (
        f"<tr><td>{escape(feature)}</td>"
        f"<td>{escape(free_access)}</td>"
        f"<td>{escape(pro_access)}</td></tr>"
    )

st.html(
    '<div class="cl-card">'
    f'<table class="cl-kv">{comparison_rows}</table>'
    "</div>"
)


# ============================================================
# CURRENT FREE USAGE
# ============================================================

if not is_pro:

    st.html(
        '<hr class="cl-divider">'
    )

    section_header(
        "",
        "Your CareerLens Free credits",
    )


    usage = get_all_feature_usage(
        user["id"]
    )


    features_to_show = [
        (
            "Resume Analyzer",
            "resume_analyzer",
        ),
        (
            "JD Match",
            "jd_match",
        ),
        (
            "AI Resume Studio",
            "resume_studio",
        ),
        (
            "Career Roadmap",
            "career_roadmap",
        ),
        (
            "Interview Coach",
            "interview_coach",
        ),
        (
            "Career Assistant",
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

            st.html(
                '<div class="cl-stat">'
                f'<div class="cl-card-title">{escape(name)}</div>'
                '<div class="cl-stat-value">'
                f"{escape(str(status['remaining']))} / "
                f"{escape(str(status['limit']))}"
                "</div>"
                '<div class="cl-stat-label">Remaining</div>'
                "</div>"
            )


# ============================================================
# FINAL CTA
# ============================================================

if not is_pro:

    st.html(
        '<hr class="cl-divider">'
    )

    section_header(
        "",
        "Prepare without Free-plan limits",
        "Choose 30, 60 or 90 days of complete CareerLens Pro access.",
    )

    if st.button(
        "View Pro pricing",
        key="bottom_show_plans",
    ):

        st.session_state[
            "show_pro_plans"
        ] = True

        st.rerun()