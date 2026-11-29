"""
CareerLens AI — Authentication
Native Streamlit Sign In / Sign Up experience.
"""

import os
import sys
import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Sign In | CareerLens AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from core.auth_service import (
    create_user,
    authenticate_user,
)


# ============================================================
# SESSION
# ============================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


# ============================================================
# STYLE
# ============================================================

st.markdown(
    """
<style>

[data-testid="stSidebar"] {
    display: none !important;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

.block-container {
    max-width: 1150px !important;
    padding-top: 4.5rem !important;
    padding-bottom: 4rem !important;
}

h1, h2, h3 {
    letter-spacing: -0.035em !important;
}

div.stButton > button {
    min-height: 46px !important;
    border-radius: 11px !important;
    font-weight: 700 !important;
}

button[kind="primary"] {
    background: linear-gradient(
        135deg,
        #4f46e5,
        #7c3aed
    ) !important;

    border: none !important;
    color: white !important;

    box-shadow:
        0 7px 20px
        rgba(79,70,229,0.20) !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 20px !important;
    border-color: #e2e8f0 !important;
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# ALREADY LOGGED IN
# ============================================================

if (
    st.session_state.authenticated
    and st.session_state.user
):

    user = st.session_state.user

    center_left, center, center_right = st.columns(
        [1, 2, 1]
    )

    with center:

        with st.container(border=True):

            st.success(
                "✓ Signed in successfully"
            )

            st.markdown(
                f"# 👋 Welcome, {user['name']}"
            )

            st.write(
                "You're already signed in to CareerLens AI."
            )

            st.metric(
                "Current Plan",
                user.get("plan", "Free"),
            )

            if st.button(
                "🚀 Open CareerLens Dashboard",
                type="primary",
                use_container_width=True,
            ):

                st.switch_page(
                    "pages/0_Dashboard.py"
)

            if st.button(
                "← Back to Home",
                use_container_width=True,
            ):

                st.switch_page(
                    "app.py"
                )

            if st.button(
                "Sign Out",
                use_container_width=True,
            ):

                st.session_state.authenticated = False
                st.session_state.user = None

                st.rerun()

    st.stop()


# ============================================================
# TOP BRAND
# ============================================================

brand_col, home_space, home_col = st.columns(
    [3, 5, 1.4],
    vertical_alignment="center",
)

with brand_col:

    st.markdown(
        "## 🎯 CareerLens AI"
    )

    st.caption(
        "CAREER INTELLIGENCE PLATFORM"
    )

with home_col:

    if st.button(
        "← Back Home",
        use_container_width=True,
    ):

        st.switch_page(
            "app.py"
        )


st.divider()


# ============================================================
# MAIN AUTH LAYOUT
# ============================================================

left, right = st.columns(
    [1, 1],
    gap="large",
    vertical_alignment="center",
)


# ============================================================
# LEFT — PRODUCT VALUE
# ============================================================

with left:

    st.caption(
        "YOUR CAREER. ONE INTELLIGENT WORKSPACE."
    )

    st.title(
        "Turn your profile into a career strategy."
    )

    st.write(
        """
Create your CareerLens account to save your career context,
understand your market position and access personalized
career-development tools.
"""
    )

    st.write("")

    with st.container(border=True):

        st.markdown(
            "### 🎁 Start with CareerLens Free"
        )

        st.write(
            "No payment is required to create your account."
        )

        st.markdown(
            """
✓ **2 Resume Analyses**

✓ **Market Fit Score**

✓ **Basic Skill Intelligence**

✓ **1 JD Match Trial**

✓ **CareerLens Profile**

✓ **Agent Activity**
"""
        )


    with st.container(border=True):

        st.markdown(
            "### 💎 Upgrade only when you need more"
        )

        st.write(
            """
CareerLens Pro unlocks AI Resume Studio,
the complete 90-day Career Roadmap,
60 personalized interview questions,
full JD matching and the AI Career Assistant.
"""
        )


# ============================================================
# RIGHT — LOGIN / SIGNUP
# ============================================================

with right:

    with st.container(border=True):

        st.markdown(
            "## Welcome to CareerLens"
        )

        st.caption(
            "Sign in or create your free account."
        )

        sign_in_tab, create_tab = st.tabs(
            [
                "🔐 Sign In",
                "✨ Create Free Account",
            ]
        )


        # ====================================================
        # SIGN IN
        # ====================================================

        with sign_in_tab:

            st.write("")

            st.markdown(
                "### Sign in to your account"
            )

            login_email = st.text_input(
                "Email Address",
                placeholder="you@example.com",
                key="auth_login_email",
            )

            login_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="auth_login_password",
            )

            st.write("")

            if st.button(
                "Sign In →",
                type="primary",
                use_container_width=True,
                key="auth_login_button",
            ):

                if (
                    not login_email
                    or not login_password
                ):

                    st.warning(
                        "Please enter your email and password."
                    )

                else:

                    with st.spinner(
                        "Signing you in..."
                    ):

                        user = authenticate_user(
                            login_email,
                            login_password,
                        )

                    if user:

                        st.session_state.authenticated = True
                        st.session_state.user = user

                        st.success(
                            f"Welcome back, {user['name']}!"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Incorrect email or password."
                        )


            st.caption(
                "🔒 Your password is securely verified."
            )


        # ====================================================
        # CREATE ACCOUNT
        # ====================================================

        with create_tab:

            st.write("")

            st.markdown(
                "### Create your free account"
            )

            st.caption(
                "Start with free CareerLens access. No payment required."
            )

            signup_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name",
                key="auth_signup_name",
            )

            signup_email = st.text_input(
                "Email Address",
                placeholder="you@example.com",
                key="auth_signup_email",
            )

            signup_password = st.text_input(
                "Create Password",
                type="password",
                placeholder="Minimum 6 characters",
                key="auth_signup_password",
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password",
                key="auth_confirm_password",
            )

            st.write("")

            if st.button(
                "Create My Free Account →",
                type="primary",
                use_container_width=True,
                key="auth_signup_button",
            ):

                if not all(
                    [
                        signup_name,
                        signup_email,
                        signup_password,
                        confirm_password,
                    ]
                ):

                    st.warning(
                        "Please complete all fields."
                    )

                elif (
                    signup_password
                    != confirm_password
                ):

                    st.error(
                        "Passwords do not match."
                    )

                elif len(
                    signup_password
                ) < 6:

                    st.error(
                        "Password must contain at least 6 characters."
                    )

                else:

                    with st.spinner(
                        "Creating your CareerLens account..."
                    ):

                        success, message = create_user(
                            signup_name,
                            signup_email,
                            signup_password,
                        )

                    if success:

                        st.success(
                            "🎉 Your CareerLens account has been created!"
                        )

                        st.info(
                            "You are starting on the **CareerLens Free Plan**. "
                            "Sign in using the account you just created."
                        )

                    else:

                        st.error(
                            message
                        )


# ============================================================
# SECURITY / PLAN NOTE
# ============================================================

st.write("")
st.divider()

note1, note2, note3 = st.columns(3)

with note1:
    st.caption(
        "🔒 Secure password hashing"
    )

with note2:
    st.caption(
        "🎁 Free account available"
    )

with note3:
    st.caption(
        "💎 Upgrade only when needed"
    )