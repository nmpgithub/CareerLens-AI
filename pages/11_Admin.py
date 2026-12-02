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
from html import escape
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
    page_icon=":material/admin_panel_settings:",
    layout="wide",
    initial_sidebar_state="auto",
)

from core.payment_service import (
    get_all_payment_requests,
    approve_payment,
    reject_payment,
    get_payment_stats,
)

from core.ui_components import (
    inject_css,
    sidebar_branding,
    page_header,
    section_header,
    empty_state,
    pill,
    CHART,
)


inject_css()
sidebar_branding()

page_header(
    "Admin",
    "Review CareerLens Pro payments and manage "
    "subscription activation.",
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

    gate_col, _ = st.columns(
        [1, 1.4]
    )

    with gate_col:

        with st.container(
            border=True
        ):

            st.html(
                '<div class="cl-card-title">Admin sign in</div>'
                '<div class="cl-card-body">Sign in to manage '
                'CareerLens payment requests.</div>'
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
# HEADER
# ============================================================

overview_left, overview_right = st.columns(
    [5, 1],
    vertical_alignment="center",
)

with overview_left:

    section_header(
        "",
        "Overview",
    )


with overview_right:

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


s1, s2, s3, s4, s5 = st.columns(
    5
)


s1.metric(
    "Total requests",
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
    "Approved revenue",
    f"₹{stats['revenue']}",
)


# ============================================================
# PENDING PAYMENTS
# ============================================================

st.divider()


pending_payments = get_all_payment_requests(
    status="Pending"
)

pending_count = len(pending_payments)


section_header(
    "",
    "Pending payment requests",
    (
        f"{pending_count} "
        f"{'payment requires' if pending_count == 1 else 'payments require'} "
        "verification."
    )
    if pending_payments
    else "",
)


if not pending_payments:

    empty_state(
        "check-circle",
        "No pending payments right now",
        "Payments that users submit for verification appear here.",
    )


else:

    for payment in pending_payments:

        with st.container(
            border=True
        ):

            # -----------------------------------------------
            # USER AND AMOUNT
            # -----------------------------------------------

            st.html(
                '<div class="cl-row">'
                '<div class="cl-wrap">'
                f'<div class="cl-card-title">{escape(str(payment["user_name"]))}</div>'
                f'<div class="cl-muted cl-small">{escape(str(payment["user_email"]))}</div>'
                '</div>'
                f'<div class="cl-stat-value">₹{escape(str(payment["amount"]))}</div>'
                '</div>'
            )


            d1, d2, d3 = st.columns(
                3
            )


            with d1:

                st.html(
                    '<div class="cl-muted cl-small">Plan</div>'
                    f'<div class="cl-text"><strong>{escape(str(payment["plan_name"]))}</strong></div>'
                )


            with d2:

                st.html(
                    '<div class="cl-muted cl-small">Validity</div>'
                    f'<div class="cl-text"><strong>{escape(str(payment["validity_days"]))} days</strong></div>'
                )


            with d3:

                submitted = payment.get(
                    "submitted_at",
                    ""
                )

                if submitted:

                    submitted = (
                        submitted
                        .replace("T", " ")
                    )

                st.html(
                    '<div class="cl-muted cl-small">Submitted</div>'
                    f'<div class="cl-text"><strong>{escape(str(submitted))}</strong></div>'
                )


            # -----------------------------------------------
            # PAYMENT DETAILS
            # -----------------------------------------------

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
                "Admin note (optional)",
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
                        f"Approve and activate "
                        f"{payment['validity_days']}-day Pro"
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
                            "Payment approved."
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
                    "Reject payment",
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

section_header(
    "",
    "Revenue",
    "Revenue analytics based on approved CareerLens Pro payments.",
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

r1, r2, r3 = st.columns(3)

r1.metric(
    "Total revenue",
    f"₹{total_revenue}",
)

r2.metric(
    "Successful sales",
    total_sales,
)

r3.metric(
    "Pending revenue",
    f"₹{pending_revenue}",
)


# ============================================================
# PLAN PERFORMANCE
# ============================================================

st.html(
    '<div class="cl-card-title">Plan performance</div>'
)

plan_performance_df = pd.DataFrame(
    {
        "Plan": [
            "1 Month",
            "2 Months",
            "3 Months",
        ],

        "Price": [
            149,
            249,
            349,
        ],

        "Plans sold": [
            len(one_month_sales),
            len(two_month_sales),
            len(three_month_sales),
        ],

        "Revenue": [
            one_month_revenue,
            two_month_revenue,
            three_month_revenue,
        ],
    }
)

st.dataframe(
    plan_performance_df,
    hide_index=True,
    use_container_width=True,
    column_config={
        "Price": st.column_config.NumberColumn(format="₹%d"),
        "Revenue": st.column_config.NumberColumn(format="₹%d"),
    },
)


chart_left, chart_right = st.columns(
    2,
    gap="large",
)


# ============================================================
# REVENUE BY PLAN CHART
# ============================================================

with chart_left:

    st.html(
        '<div class="cl-card-title">Revenue by plan</div>'
    )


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
        color=CHART["blue"],
    )


# ============================================================
# SALES BY PLAN CHART
# ============================================================

with chart_right:

    st.html(
        '<div class="cl-card-title">Plan sales</div>'
    )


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
        color=CHART["blue"],
    )


# ============================================================
# RECENT APPROVED TRANSACTIONS
# ============================================================

st.html(
    '<div class="cl-card-title">Recent revenue transactions</div>'
)


if not revenue_approved:

    st.html(
        '<p class="cl-muted">No approved revenue transactions yet.</p>'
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

section_header(
    "",
    "All payment requests",
)


all_payments = get_all_payment_requests()


if not all_payments:

    empty_state(
        "inbox",
        "No payments yet",
        "No CareerLens payments have been submitted yet.",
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
        column_config={
            "Admin Note": st.column_config.TextColumn("Admin note"),
        },
    )


# ============================================================
# APPROVED PAYMENTS
# ============================================================

st.divider()

approved_payments = get_all_payment_requests(
    status="Approved"
)


section_header(
    "",
    "Approved Pro purchases",
)


if not approved_payments:

    st.html(
        '<p class="cl-muted">No Pro payments have been approved yet.</p>'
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

                st.html(
                    '<div class="cl-wrap">'
                    '<div class="cl-muted cl-small">User</div>'
                    f'<div class="cl-text"><strong>{escape(str(payment["user_name"]))}</strong></div>'
                    f'<div class="cl-muted cl-small">{escape(str(payment["user_email"]))}</div>'
                    '</div>'
                )


            with c2:

                st.html(
                    '<div class="cl-muted cl-small">Plan</div>'
                    f'<div class="cl-text"><strong>{escape(str(payment["plan_name"]))}</strong></div>'
                )


            with c3:

                st.html(
                    '<div class="cl-muted cl-small">Payment</div>'
                    f'<div class="cl-text"><strong>₹{escape(str(payment["amount"]))}</strong></div>'
                )


            with c4:

                st.html(
                    '<div class="cl-muted cl-small">Status</div>'
                    f'<div>{pill("Approved", "green")}</div>'
                )