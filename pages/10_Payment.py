"""
CareerLens AI — Pro Payment Page

Selected Plan
→ UPI QR Payment
→ UTR Submission
→ Pending Admin Verification
"""

import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Payment | CareerLens AI",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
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
    st.warning(
        "Please sign in before purchasing CareerLens Pro."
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


# ============================================================
# ACTIVE PRO CHECK
# ============================================================

subscription = get_subscription_status(
    user["id"]
)

if subscription["is_pro"]:

    st.success(
        f"💎 You already have "
        f"{subscription['plan_name']}."
    )

    st.info(
        f"Your CareerLens Pro subscription has "
        f"{subscription['days_remaining']} days remaining."
    )

    if st.button(
        "← Back to Dashboard",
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

    st.warning(
        "No CareerLens Pro plan has been selected."
    )

    if st.button(
        "← Choose a Plan",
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

    st.error(
        "The selected CareerLens Pro plan is invalid."
    )

    if st.button(
        "← Back to Plans"
    ):
        st.switch_page(
            "pages/9_Plans.py"
        )

    st.stop()


plan_name = plan["name"]
plan_price = plan["price"]
plan_days = plan["days"]


# ============================================================
# STYLE
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1150px;
        padding-top: 2.3rem;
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
        "CAREERLENS PRO CHECKOUT"
    )

    st.title(
        "Complete your CareerLens Pro upgrade."
    )

    st.write(
        "Pay using the CareerLens UPI QR and submit "
        "your transaction details for verification."
    )


with header_right:

    if st.button(
        "← Plans",
        use_container_width=True,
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

    st.divider()

    st.warning(
        "⏳ You already have a payment pending verification."
    )

    st.markdown(
        f"""
### Payment submitted

**Plan:** {latest_payment['plan_name']}

**Amount:** ₹{latest_payment['amount']}

**Transaction ID:** {latest_payment['transaction_id']}

**Status:** ⏳ Pending Verification
"""
    )

    st.info(
        "CareerLens Pro will activate after your "
        "payment is approved by the administrator."
    )

    if st.button(
        "← Back to Dashboard",
        type="primary",
        use_container_width=True,
    ):
        st.switch_page(
            "pages/0_Dashboard.py"
        )

    st.stop()


# ============================================================
# ORDER SUMMARY
# ============================================================

st.divider()

st.caption(
    "ORDER SUMMARY"
)

st.header(
    "Your selected plan"
)


summary1, summary2, summary3 = st.columns(
    3
)


with summary1:

    with st.container(
        border=True
    ):

        st.caption(
            "PLAN"
        )

        st.markdown(
            f"### 💎 {plan_name}"
        )


with summary2:

    with st.container(
        border=True
    ):

        st.caption(
            "AMOUNT"
        )

        st.markdown(
            f"## ₹{plan_price}"
        )


with summary3:

    with st.container(
        border=True
    ):

        st.caption(
            "VALIDITY"
        )

        st.markdown(
            f"## {plan_days} Days"
        )


# ============================================================
# PAYMENT
# ============================================================

st.divider()

st.caption(
    "PAYMENT"
)

st.header(
    f"Pay ₹{plan_price}"
)


payment_left, payment_right = st.columns(
    [1, 1.25],
    gap="large",
)


# ============================================================
# LEFT — QR
# ============================================================

with payment_left:

    with st.container(
        border=True
    ):

        st.markdown(
            "### 📱 Scan & Pay"
        )

        st.write(
            f"Pay exactly **₹{plan_price}** "
            "using the UPI QR below."
        )

        st.write("")

        # ----------------------------------------------------
        # QR IMAGE
        # ----------------------------------------------------

        if QR_PATH.exists():

            qr_left, qr_center, qr_right = st.columns(
                [1, 2, 1]
            )

            with qr_center:

                st.image(
                    str(QR_PATH),
                    width=240,
                )

        else:

            st.error(
                "UPI QR image could not be found."
            )

            st.caption(
                "Expected file: "
                "pages/Assets/careerlens_upi_qr.png"
            )


        st.write("")

        st.success(
            f"Amount to Pay: ₹{plan_price}"
        )

        st.caption(
            "You can scan this QR using any supported UPI app."
        )

        st.divider()

        st.markdown(
            "### Payment Instructions"
        )

        st.markdown(
            f"""
1. Open your UPI payment app.

2. Scan the QR code shown above.

3. Pay exactly **₹{plan_price}**.

4. Wait for the payment to complete successfully.

5. Copy the **UPI UTR / Transaction ID**.

6. Enter the details in the verification form.
"""
        )


# ============================================================
# RIGHT — PAYMENT FORM
# ============================================================

with payment_right:

    with st.container(
        border=True
    ):

        st.markdown(
            "### 🧾 Submit Payment Details"
        )

        st.write(
            "After completing the payment, submit "
            "your transaction details below."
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
                "🎉 Payment details submitted successfully!"
            )

            st.info(
                "⏳ Your payment is now pending verification. "
                "CareerLens Pro will activate only after "
                "administrator approval."
            )

            st.balloons()

            st.session_state[
                "payment_submitted"
            ] = True


            if st.button(
                "Go to Dashboard →",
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

st.caption(
    "HOW ACTIVATION WORKS"
)

st.header(
    "Your Pro access starts after verification."
)


step1, step2, step3 = st.columns(
    3
)


with step1:

    with st.container(
        border=True
    ):

        st.markdown(
            "### 1️⃣ Pay"
        )

        st.write(
            f"Scan the UPI QR and pay ₹{plan_price}."
        )


with step2:

    with st.container(
        border=True
    ):

        st.markdown(
            "### 2️⃣ Verify"
        )

        st.write(
            "Submit your UTR. The payment remains "
            "Pending until administrator verification."
        )


with step3:

    with st.container(
        border=True
    ):

        st.markdown(
            "### 3️⃣ Activate"
        )

        st.write(
            f"After approval, all CareerLens Pro "
            f"services unlock for {plan_days} days."
        )


# ============================================================
# IMPORTANT NOTE
# ============================================================

st.info(
    "Your Pro validity begins when the administrator "
    "approves the payment — not when the payment request "
    "is submitted."
)