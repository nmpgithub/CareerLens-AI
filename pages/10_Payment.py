"""
CareerLens AI — Pro Payment Page

Selected Plan
→ UPI QR Payment
→ UTR Submission
→ Pending Admin Verification
"""

import os
import sys
from html import escape
from pathlib import Path

import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Payment | CareerLens AI",
    page_icon=":material/payments:",
    layout="wide",
    initial_sidebar_state="auto",
)

from core.auth_service import (
    get_user_by_id,
    get_pro_plan,
    get_subscription_status,
)

from core.payment_service import (
    submit_payment_request,
    get_latest_payment_request,
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    notice,
    pill,
)


inject_css()
sidebar_branding()

page_header(
    "Payment",
    "Pay with the CareerLens UPI QR, then submit your "
    "transaction details for verification.",
)


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

QR_PATH = (
    Path(__file__).resolve().parent
    / "careerlens_upi_qr.png"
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
        "Please sign in before purchasing CareerLens Pro.",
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


# ============================================================
# ACTIVE PRO CHECK
# ============================================================

subscription = get_subscription_status(
    user["id"]
)

if subscription["is_pro"]:

    notice(
        f"You already have "
        f"{escape(str(subscription['plan_name']))}.",
        f"Your CareerLens Pro subscription has "
        f"{escape(str(subscription['days_remaining']))} days remaining.",
        tone="success",
    )

    if st.button(
        "Back to dashboard",
        type="primary",
    ):
        st.switch_page(
            "pages/0_Dashboard.py"
        )

    st.stop()


# ============================================================
# SELECTED PLAN
# ============================================================

plan_key = st.session_state.get(
    "selected_plan"
)

if not plan_key:

    notice(
        "No CareerLens Pro plan has been selected.",
        "Choose a plan to continue to payment.",
        tone="warning",
    )

    if st.button(
        "Choose a plan",
        type="primary",
    ):
        st.switch_page(
            "pages/9_Plans.py"
        )

    st.stop()


plan = get_pro_plan(
    plan_key
)

if not plan:

    notice(
        "The selected CareerLens Pro plan is invalid.",
        "Go back to Plans and choose a plan again.",
        tone="danger",
    )

    if st.button(
        "Back to plans"
    ):
        st.switch_page(
            "pages/9_Plans.py"
        )

    st.stop()


plan_name = plan["name"]
plan_price = plan["price"]
plan_days = plan["days"]


# ============================================================
# HEADER
# ============================================================

if st.button(
    "Back to plans",
    icon=":material/arrow_back:",
):
    st.switch_page(
        "pages/9_Plans.py"
    )


# ============================================================
# CHECK EXISTING PAYMENT
# ============================================================

latest_payment = get_latest_payment_request(
    user["id"]
)


if (
    latest_payment
    and latest_payment["status"] == "Pending"
):

    notice(
        "You already have a payment pending verification.",
        "CareerLens Pro will activate after your "
        "payment is approved by the administrator.",
        tone="warning",
    )

    st.html(
        '<div class="cl-card cl-measure">'
        '<div class="cl-card-title">Payment submitted</div>'
        '<table class="cl-kv">'
        '<tr><td>Plan</td>'
        f'<td class="cl-wrap">{escape(str(latest_payment["plan_name"]))}</td></tr>'
        '<tr><td>Amount</td>'
        f'<td>₹{escape(str(latest_payment["amount"]))}</td></tr>'
        '<tr><td>Transaction ID</td>'
        f'<td class="cl-wrap">{escape(str(latest_payment["transaction_id"]))}</td></tr>'
        '<tr><td>Status</td>'
        f'<td>{pill("Pending verification", "amber")}</td></tr>'
        '</table>'
        '</div>'
    )

    if st.button(
        "Back to dashboard",
        type="primary",
    ):
        st.switch_page(
            "pages/0_Dashboard.py"
        )

    st.stop()


# ============================================================
# ORDER SUMMARY
# ============================================================

section_header(
    "",
    "Order summary",
)

with st.container(
    border=True
):

    summary_plan, summary_amount, summary_days = st.columns(
        3
    )

    with summary_plan:

        st.html(
            '<div class="cl-muted cl-small">Plan</div>'
            f'<div class="cl-text"><strong>{escape(str(plan_name))}</strong></div>'
        )

    with summary_amount:

        st.html(
            '<div class="cl-muted cl-small">Amount</div>'
            f'<div class="cl-text"><strong>₹{escape(str(plan_price))}</strong></div>'
        )

    with summary_days:

        st.html(
            '<div class="cl-muted cl-small">Validity</div>'
            f'<div class="cl-text"><strong>{escape(str(plan_days))} days</strong></div>'
        )


# ============================================================
# PAYMENT
# ============================================================

st.divider()

section_header(
    "",
    f"Pay ₹{plan_price}",
)


payment_left, payment_right = st.columns(
    [1, 1.25],
    gap="large",
)


# ============================================================
# LEFT: QR
# ============================================================

with payment_left:

    with st.container(
        border=True
    ):

        st.html(
            '<div class="cl-card-title">Scan and pay</div>'
            '<div class="cl-card-body">Pay exactly '
            f'<strong>₹{escape(str(plan_price))}</strong> '
            'using the UPI QR below.</div>'
        )

        # ----------------------------------------------------
        # QR IMAGE
        # ----------------------------------------------------

        if QR_PATH.exists():

            st.image(
                str(QR_PATH),
                width=240,
            )

        else:

            notice(
                "UPI QR image could not be found.",
                "Expected file: "
                "pages/Assets/careerlens_upi_qr.png",
                tone="danger",
            )

        st.caption(
            "You can scan this QR using any supported UPI app."
        )

        st.html(
            '<hr class="cl-divider">'
            '<div class="cl-card-title">Payment instructions</div>'
            '<ol class="cl-list">'
            '<li><span class="cl-num">1</span>'
            '<span>Open your UPI payment app.</span></li>'
            '<li><span class="cl-num">2</span>'
            '<span>Scan the QR code shown above.</span></li>'
            '<li><span class="cl-num">3</span>'
            f'<span>Pay exactly <strong>₹{escape(str(plan_price))}</strong>.</span></li>'
            '<li><span class="cl-num">4</span>'
            '<span>Wait for the payment to complete successfully.</span></li>'
            '<li><span class="cl-num">5</span>'
            '<span>Copy the <strong>UPI UTR / Transaction ID</strong>.</span></li>'
            '<li><span class="cl-num">6</span>'
            '<span>Enter the details in the verification form.</span></li>'
            '</ol>'
        )


# ============================================================
# RIGHT: PAYMENT FORM
# ============================================================

with payment_right:

    with st.container(
        border=True
    ):

        st.html(
            '<div class="cl-card-title">Submit payment details</div>'
            '<div class="cl-card-body">After completing the payment, '
            'submit your transaction details below.</div>'
        )


        st.text_input(
            "Account",
            value=user["email"],
            disabled=True,
        )


        st.text_input(
            "Selected Plan",
            value=plan_name,
            disabled=True,
        )


        st.text_input(
            "Amount",
            value=f"₹{plan_price}",
            disabled=True,
        )


        transaction_id = st.text_input(
            "UPI UTR / Transaction ID",
            placeholder=(
                "Enter the UTR / transaction ID "
                "shown in your payment app"
            ),
            max_chars=50,
        )


        payer_name = st.text_input(
            "Payer Name",
            placeholder=(
                "Enter the name used for payment"
            ),
            max_chars=100,
        )


        confirmation = st.checkbox(
            f"I confirm that I paid ₹{plan_price} "
            f"for {plan_name}."
        )


        submit_payment = st.button(
            "Submit Payment for Verification →",
            type="primary",
            use_container_width=True,
        )


# ============================================================
# SUBMIT PAYMENT
# ============================================================

if submit_payment:

    transaction_id = (
        transaction_id
        or ""
    ).strip()


    payer_name = (
        payer_name
        or ""
    ).strip()


    if len(transaction_id) < 6:

        st.error(
            "Please enter a valid UPI UTR / Transaction ID."
        )


    elif len(payer_name) < 2:

        st.error(
            "Please enter the payer name."
        )


    elif not confirmation:

        st.error(
            "Please confirm that the payment has been completed."
        )


    else:

        success, message = submit_payment_request(
            user_id=user["id"],
            plan_key=plan_key,
            transaction_id=transaction_id,
            payer_name=payer_name,
        )


        if success:

            st.success(
                "Payment details submitted successfully."
            )

            st.info(
                "Your payment is now pending verification. "
                "CareerLens Pro will activate only after "
                "administrator approval."
            )

            st.balloons()

            st.session_state[
                "payment_submitted"
            ] = True


            if st.button(
                "Go to dashboard",
                type="primary",
                key="payment_dashboard",
            ):

                st.switch_page(
                    "pages/0_Dashboard.py"
                )


        else:

            st.error(
                message
            )


# ============================================================
# HOW ACTIVATION WORKS
# ============================================================

st.divider()

section_header(
    "",
    "How activation works",
    "Your Pro access starts after verification.",
)

st.html(
    '<ol class="cl-list">'
    '<li><span class="cl-num">1</span>'
    '<span><strong>Pay.</strong> Scan the UPI QR and pay '
    f'₹{escape(str(plan_price))}.</span></li>'
    '<li><span class="cl-num">2</span>'
    '<span><strong>Verify.</strong> Submit your UTR. The payment remains '
    'Pending until administrator verification.</span></li>'
    '<li><span class="cl-num">3</span>'
    '<span><strong>Activate.</strong> After approval, all CareerLens Pro '
    f'services unlock for {escape(str(plan_days))} days.</span></li>'
    '</ol>'
)


# ============================================================
# IMPORTANT NOTE
# ============================================================

notice(
    "When your Pro validity begins",
    "Your Pro validity begins when the administrator "
    "approves the payment, not when the payment request "
    "is submitted.",
    tone="info",
)