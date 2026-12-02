"""
CareerLens AI - Authentication
Native Streamlit Sign In / Sign Up experience.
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
    page_title="Sign In | CareerLens AI",
    page_icon=":material/login:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from core.auth_service import (
    create_user,
    authenticate_user,
)
from core.ui_components import (
    LOGO_MARK,
    check_list,
    icon,
    inject_css,
    pill,
    section_header,
)

inject_css("auth")


# ============================================================
# SESSION
# ============================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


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

            st.html(
                '<div class="cl-section-head">'
                '<div class="cl-row">'
                f'<h2 class="cl-section-title cl-wrap">Welcome, {escape(str(user["name"]))}</h2>'
                f'{pill("Signed in", "green")}'
                '</div>'
                '<p class="cl-section-subtitle">'
                "You're already signed in to CareerLens AI."
                '</p>'
                '</div>'
                '<table class="cl-kv"><tr><td>Current plan</td>'
                f'<td>{pill(user.get("plan", "Free"), "blue")}</td></tr></table>'
            )

            if st.button(
                "Open dashboard",
                type="primary",
                width="stretch",
            ):

                st.switch_page(
                    "pages/0_Dashboard.py"
                )

            home_col, sign_out_col = st.columns(2)

            with home_col:

                if st.button(
                    "Back to home",
                    width="stretch",
                ):

                    st.switch_page(
                        "app.py"
                    )

            with sign_out_col:

                if st.button(
                    "Sign out",
                    width="stretch",
                ):

                    st.session_state.authenticated = False
                    st.session_state.user = None

                    st.rerun()

    st.stop()


# ============================================================
# TOP BRAND
# ============================================================

# A horizontal container keeps the brand and the button on one row on
# phones too (columns would stack them).
with st.container(
    horizontal=True,
    horizontal_alignment="distribute",
    vertical_alignment="center",
):

    st.html(
        f'<div class="cl-auth-brand">{LOGO_MARK}CareerLens AI</div>',
        width="content",
    )

    if st.button(
        "Back to home",
        width="content",
    ):

        st.switch_page(
            "app.py"
        )


st.html('<hr class="cl-divider">')


# ============================================================
# MAIN AUTH LAYOUT
# One centred column: the account card, then what the free
# plan includes.
# ============================================================

left, center, right = st.columns(
    [1, 2, 1],
)


# ============================================================
# LOGIN / SIGNUP
# ============================================================

with center:

    with st.container(border=True):

        section_header(
            "",
            "Welcome to CareerLens",
            "Sign in or create your free account.",
        )

        sign_in_tab, create_tab = st.tabs(
            [
                "Sign in",
                "Create free account",
            ]
        )


        # ====================================================
        # SIGN IN
        # ====================================================

        with sign_in_tab:

            login_email = st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="auth_login_email",
            )

            login_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="auth_login_password",
            )

            if st.button(
                "Sign in",
                type="primary",
                width="stretch",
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


            st.html(
                f'<div class="cl-muted cl-small">{icon("lock", 14)} '
                "Your password is securely verified.</div>"
            )


        # ====================================================
        # CREATE ACCOUNT
        # ====================================================

        with create_tab:

            signup_name = st.text_input(
                "Full name",
                placeholder="Enter your full name",
                key="auth_signup_name",
            )

            signup_email = st.text_input(
                "Email address",
                placeholder="you@example.com",
                key="auth_signup_email",
            )

            signup_password = st.text_input(
                "Create password",
                type="password",
                placeholder="Minimum 6 characters",
                key="auth_signup_password",
            )

            st.html(
                '<div class="cl-muted cl-small">Use at least 6 characters.</div>'
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password",
                placeholder="Re-enter your password",
                key="auth_confirm_password",
            )

            if st.button(
                "Create my free account",
                type="primary",
                width="stretch",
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
                            "Your CareerLens account has been created."
                        )

                        st.info(
                            "You are starting on the **CareerLens Free Plan**. "
                            "Sign in using the account you just created."
                        )

                    else:

                        st.error(
                            message
                        )


            st.html(
                f'<div class="cl-muted cl-small">{icon("lock", 14)} '
                "Secure password hashing.</div>"
            )


    # ========================================================
    # WHAT THE FREE PLAN INCLUDES
    # One st.html so the heading sits with its list.
    # ========================================================

    st.html(
        '<div class="cl-section-head">'
        '<h2 class="cl-section-title">Start with CareerLens Free</h2>'
        '<p class="cl-section-subtitle">No payment is required to create your account.</p>'
        '</div>'
        + check_list(
            [
                "2 Resume Analyses",
                "Market Fit Score",
                "Basic Skill Intelligence",
                "1 JD Match Trial",
                "CareerLens Profile",
                "Agent Activity",
            ]
        )
        + '<div class="cl-note"><strong>Upgrade only when you need more.</strong> '
        "CareerLens Pro unlocks AI Resume Studio, the complete 90-day Career Roadmap, "
        "60 personalized interview questions, full JD matching and the AI Career Assistant."
        "</div>"
    )