"""
CareerLens AI — Admin Payment Dashboard

Admin can:
- View pending payment requests
- Approve payments
- Reject payments
- Automatically activate CareerLens Pro
- View payment history
- View revenue statistics
"""

import os
import sys
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(__file__))
)

st.set_page_config(
    page_title="Admin | CareerLens AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

from core.payment_service import (
    get_all_payment_requests,
    approve_payment,
    reject_payment,
    get_payment_stats,
)


# ============================================================
# SIMPLE ADMIN ACCESS
# ============================================================
# For the project/demo, admin access is protected by a
# separate password stored in .env.
# ============================================================

ADMIN_PASSWORD = "CareerLens@2026"


if not st.session_state.get(
    "admin_authenticated",
    False,
):

    st.title("🛡️ CareerLens Admin")

    st.write(
        "Sign in to manage CareerLens payment requests."
    )

    admin_password = st.text_input(
        "Admin Password",
        type="password",
        placeholder="Enter admin password",
    )

    if st.button(
        "Login as Admin →",
        type="primary",
    ):

        if admin_password == ADMIN_PASSWORD:

            st.session_state[
                "admin_authenticated"
            ] = True

            st.rerun()

        else:

            st.error(
                "Incorrect admin password."
            )

    st.stop()


# ============================================================
# STYLE
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1350px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        letter-spacing: -0.035em;
    }

    div.stButton > button {
        min-height: 44px;
        border-radius: 10px;
        font-weight: 700;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px !important;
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
        "CAREERLENS ADMIN"
    )

    st.title(
        "Payment Verification Dashboard"
    )

    st.write(
        "Review CareerLens Pro payments and "
        "manage subscription activation."
    )


with header_right:

    if st.button(
        "Sign Out",
        use_container_width=True,
    ):

        st.session_state[
            "admin_authenticated"
        ] = False

        st.rerun()


# ============================================================
# PAYMENT STATS
# ============================================================

stats = get_payment_stats()


st.divider()

st.caption(
    "PAYMENT OVERVIEW"
)


s1, s2, s3, s4, s5 = st.columns(
    5
)


s1.metric(
    "Total Requests",
    stats["total"],
)

s2.metric(
    "Pending",
    stats["pending"],
)

s3.metric(
    "Approved",
    stats["approved"],
)

s4.metric(
    "Rejected",
    stats["rejected"],
)

s5.metric(
    "Approved Revenue",
    f"₹{stats['revenue']}",
)


# ============================================================
# PENDING PAYMENTS
# ============================================================

st.divider()

st.caption(
    "ACTION REQUIRED"
)

st.header(
    "Pending Payment Requests"
)


pending_payments = get_all_payment_requests(
    status="Pending"
)


if not pending_payments:

    st.success(
        "✅ No pending payments right now."
    )


else:

    st.info(
        f"{len(pending_payments)} payment "
        f"{'requires' if len(pending_payments) == 1 else 'require'} "
        "verification."
    )


    for payment in pending_payments:

        with st.container(
            border=True
        ):

            top1, top2, top3 = st.columns(
                [2, 1, 1]
            )


            # -----------------------------------------------
            # USER
            # -----------------------------------------------

            with top1:

                st.markdown(
                    f"### 👤 {payment['user_name']}"
                )

                st.write(
                    payment["user_email"]
                )


            # -----------------------------------------------
            # AMOUNT
            # -----------------------------------------------

            with top2:

                st.caption(
                    "AMOUNT"
                )

                st.markdown(
                    f"## ₹{payment['amount']}"
                )


            # -----------------------------------------------
            # STATUS
            # -----------------------------------------------

            with top3:

                st.caption(
                    "STATUS"
                )

                st.warning(
                    "⏳ Pending"
                )


            st.divider()


            d1, d2, d3 = st.columns(
                3
            )


            with d1:

                st.caption(
                    "PLAN"
                )

                st.markdown(
                    f"**{payment['plan_name']}**"
                )


            with d2:

                st.caption(
                    "VALIDITY"
                )

                st.markdown(
                    f"**{payment['validity_days']} Days**"
                )


            with d3:

                st.caption(
                    "SUBMITTED"
                )

                submitted = payment.get(
                    "submitted_at",
                    ""
                )

                if submitted:

                    submitted = (
                        submitted
                        .replace("T", " ")
                    )

                st.markdown(
                    f"**{submitted}**"
                )


            st.write("")


            # -----------------------------------------------
            # PAYMENT DETAILS
            # -----------------------------------------------

            st.caption(
                "PAYMENT DETAILS"
            )


            p1, p2 = st.columns(
                2
            )


            with p1:

                st.text_input(
                    "UPI UTR / Transaction ID",
                    value=payment[
                        "transaction_id"
                    ],
                    disabled=True,
                    key=(
                        f"utr_{payment['id']}"
                    ),
                )


            with p2:

                st.text_input(
                    "Payer Name",
                    value=payment[
                        "payer_name"
                    ],
                    disabled=True,
                    key=(
                        f"payer_{payment['id']}"
                    ),
                )


            # -----------------------------------------------
            # ADMIN NOTE
            # -----------------------------------------------

            admin_note = st.text_area(
                "Admin Note (optional)",
                placeholder=(
                    "Add verification note..."
                ),
                key=(
                    f"note_{payment['id']}"
                ),
            )


            # -----------------------------------------------
            # APPROVE / REJECT
            # -----------------------------------------------

            approve_col, reject_col = st.columns(
                2
            )


            with approve_col:

                if st.button(
                    (
                        f"✅ Approve & Activate "
                        f"{payment['validity_days']}-Day Pro"
                    ),
                    type="primary",
                    use_container_width=True,
                    key=(
                        f"approve_{payment['id']}"
                    ),
                ):

                    success, message = approve_payment(
                        payment_id=payment["id"],
                        admin_note=admin_note,
                    )


                    if success:

                        st.success(
                            "💎 Payment approved!"
                        )

                        st.success(
                            message
                        )

                        st.balloons()

                        st.rerun()

                    else:

                        st.error(
                            message
                        )


            with reject_col:

                if st.button(
                    "❌ Reject Payment",
                    use_container_width=True,
                    key=(
                        f"reject_{payment['id']}"
                    ),
                ):

                    success, message = reject_payment(
                        payment_id=payment["id"],
                        admin_note=admin_note,
                    )


                    if success:

                        st.warning(
                            message
                        )

                        st.rerun()

                    else:

                        st.error(
                            message
                        )

# ============================================================
# REVENUE DASHBOARD
# ============================================================

st.divider()

st.caption("REVENUE ANALYTICS")

st.header("💰 CareerLens Revenue Dashboard")

st.write(
    "Revenue analytics based on approved CareerLens Pro payments."
)

# Get payment records
revenue_all_payments = get_all_payment_requests()

revenue_approved = [
    payment
    for payment in revenue_all_payments
    if payment["status"] == "Approved"
]

revenue_pending = [
    payment
    for payment in revenue_all_payments
    if payment["status"] == "Pending"
]


# ============================================================
# REVENUE CALCULATIONS
# ============================================================

total_revenue = sum(
    int(payment["amount"])
    for payment in revenue_approved
)

pending_revenue = sum(
    int(payment["amount"])
    for payment in revenue_pending
)

total_sales = len(
    revenue_approved
)


# Plan-wise sales

one_month_sales = [
    payment
    for payment in revenue_approved
    if payment["plan_key"] == "pro_1_month"
]

two_month_sales = [
    payment
    for payment in revenue_approved
    if payment["plan_key"] == "pro_2_months"
]

three_month_sales = [
    payment
    for payment in revenue_approved
    if payment["plan_key"] == "pro_3_months"
]


one_month_revenue = sum(
    int(payment["amount"])
    for payment in one_month_sales
)

two_month_revenue = sum(
    int(payment["amount"])
    for payment in two_month_sales
)

three_month_revenue = sum(
    int(payment["amount"])
    for payment in three_month_sales
)


# ============================================================
# MAIN REVENUE METRICS
# ============================================================

r1, r2, r3, r4 = st.columns(4)

r1.metric(
    "💰 Total Revenue",
    f"₹{total_revenue}",
)

r2.metric(
    "✅ Successful Sales",
    total_sales,
)

r3.metric(
    "⏳ Pending Revenue",
    f"₹{pending_revenue}",
)

r4.metric(
    "💎 Pro Purchases",
    total_sales,
)


# ============================================================
# PLAN PERFORMANCE
# ============================================================

st.write("")

st.subheader("Plan Performance")

plan1, plan2, plan3 = st.columns(3)


with plan1:

    with st.container(border=True):

        st.markdown("### 💎 1 Month")

        st.markdown("## ₹149")

        st.metric(
            "Plans Sold",
            len(one_month_sales),
        )

        st.metric(
            "Revenue",
            f"₹{one_month_revenue}",
        )


with plan2:

    with st.container(border=True):

        st.markdown("### 💎 2 Months")

        st.markdown("## ₹249")

        st.metric(
            "Plans Sold",
            len(two_month_sales),
        )

        st.metric(
            "Revenue",
            f"₹{two_month_revenue}",
        )


with plan3:

    with st.container(border=True):

        st.markdown("### 💎 3 Months")

        st.markdown("## ₹349")

        st.metric(
            "Plans Sold",
            len(three_month_sales),
        )

        st.metric(
            "Revenue",
            f"₹{three_month_revenue}",
        )


# ============================================================
# REVENUE BY PLAN CHART
# ============================================================

st.write("")

st.subheader("Revenue by Plan")


revenue_chart_df = pd.DataFrame(
    {
        "Plan": [
            "1 Month",
            "2 Months",
            "3 Months",
        ],

        "Revenue": [
            one_month_revenue,
            two_month_revenue,
            three_month_revenue,
        ],
    }
)


st.bar_chart(
    revenue_chart_df,
    x="Plan",
    y="Revenue",
)


# ============================================================
# SALES BY PLAN CHART
# ============================================================

st.write("")

st.subheader("Plan Sales")


sales_chart_df = pd.DataFrame(
    {
        "Plan": [
            "1 Month",
            "2 Months",
            "3 Months",
        ],

        "Sales": [
            len(one_month_sales),
            len(two_month_sales),
            len(three_month_sales),
        ],
    }
)


st.bar_chart(
    sales_chart_df,
    x="Plan",
    y="Sales",
)


# ============================================================
# RECENT APPROVED TRANSACTIONS
# ============================================================

st.write("")

st.subheader("Recent Revenue Transactions")


if not revenue_approved:

    st.info(
        "No approved revenue transactions yet."
    )

else:

    recent_rows = []

    for payment in revenue_approved[:10]:

        recent_rows.append(
            {
                "User":
                    payment["user_name"],

                "Plan":
                    payment["plan_name"],

                "Amount":
                    f"₹{payment['amount']}",

                "UTR":
                    payment["transaction_id"],

                "Approved":
                    (
                        payment.get(
                            "reviewed_at",
                            ""
                        )
                        or ""
                    ).replace(
                        "T",
                        " "
                    ),
            }
        )


    recent_df = pd.DataFrame(
        recent_rows
    )


    st.dataframe(
        recent_df,
        hide_index=True,
        use_container_width=True,
    )
# ============================================================
# PAYMENT HISTORY
# ============================================================

st.divider()

st.caption(
    "PAYMENT HISTORY"
)

st.header(
    "All Payment Requests"
)


all_payments = get_all_payment_requests()


if not all_payments:

    st.info(
        "No CareerLens payments have been submitted yet."
    )


else:

    payment_rows = []


    for payment in all_payments:

        payment_rows.append(
            {
                "ID":
                    payment["id"],

                "User":
                    payment["user_name"],

                "Email":
                    payment["user_email"],

                "Plan":
                    payment["plan_name"],

                "Amount":
                    f"₹{payment['amount']}",

                "Days":
                    payment["validity_days"],

                "UTR":
                    payment["transaction_id"],

                "Payer":
                    payment["payer_name"],

                "Status":
                    payment["status"],

                "Submitted":
                    (
                        payment.get(
                            "submitted_at",
                            ""
                        )
                        .replace(
                            "T",
                            " "
                        )
                    ),

                "Reviewed":
                    (
                        payment.get(
                            "reviewed_at",
                            ""
                        )
                        or ""
                    ).replace(
                        "T",
                        " "
                    ),

                "Admin Note":
                    payment.get(
                        "admin_note",
                        "",
                    )
                    or "",
            }
        )


    payment_df = pd.DataFrame(
        payment_rows
    )


    st.dataframe(
        payment_df,
        hide_index=True,
        use_container_width=True,
    )


# ============================================================
# APPROVED PAYMENTS
# ============================================================

st.divider()

approved_payments = get_all_payment_requests(
    status="Approved"
)


st.caption(
    "SUBSCRIPTIONS"
)

st.header(
    "Approved Pro Purchases"
)


if not approved_payments:

    st.info(
        "No Pro payments have been approved yet."
    )


else:

    for payment in approved_payments:

        with st.container(
            border=True
        ):

            c1, c2, c3, c4 = st.columns(
                4
            )


            with c1:

                st.caption(
                    "USER"
                )

                st.markdown(
                    f"**{payment['user_name']}**"
                )

                st.caption(
                    payment["user_email"]
                )


            with c2:

                st.caption(
                    "PLAN"
                )

                st.markdown(
                    f"**{payment['plan_name']}**"
                )


            with c3:

                st.caption(
                    "PAYMENT"
                )

                st.markdown(
                    f"**₹{payment['amount']}**"
                )


            with c4:

                st.caption(
                    "STATUS"
                )

                st.success(
                    "Approved"
                )


# ============================================================
# ADMIN NOTE
# ============================================================

st.divider()

st.caption(
    "CareerLens Admin · Payment Verification"
)