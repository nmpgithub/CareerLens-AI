"""
CareerLens AI — Payment Service

Handles:
- Pro payment requests
- UTR / Transaction ID storage
- Pending / Approved / Rejected status
- Admin payment verification
- Pro activation after approval
"""

import sqlite3
from datetime import datetime

from core.auth_service import (
    DB_PATH,
    get_pro_plan,
    activate_pro_subscription,
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_payment_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================
# INITIALIZE PAYMENT TABLE
# ============================================================

def init_payment_db():

    with get_payment_connection() as conn:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS payment_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                plan_key TEXT NOT NULL,
                plan_name TEXT NOT NULL,

                amount INTEGER NOT NULL,
                validity_days INTEGER NOT NULL,

                transaction_id TEXT NOT NULL UNIQUE,
                payer_name TEXT NOT NULL,

                status TEXT NOT NULL DEFAULT 'Pending',

                submitted_at TEXT NOT NULL,

                reviewed_at TEXT,
                admin_note TEXT,

                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )

        conn.commit()


# ============================================================
# SUBMIT PAYMENT
# ============================================================

def submit_payment_request(
    user_id: int,
    plan_key: str,
    transaction_id: str,
    payer_name: str,
):
    """
    Submit payment for admin verification.

    IMPORTANT:
    This does NOT activate Pro.
    """

    init_payment_db()

    transaction_id = (
        transaction_id
        or ""
    ).strip()

    payer_name = (
        payer_name
        or ""
    ).strip()


    if len(transaction_id) < 6:

        return (
            False,
            "Please enter a valid UPI UTR / Transaction ID.",
        )


    if len(payer_name) < 2:

        return (
            False,
            "Please enter the payer name.",
        )


    plan = get_pro_plan(
        plan_key
    )


    if not plan:

        return (
            False,
            "Invalid CareerLens Pro plan.",
        )


    # --------------------------------------------------------
    # PREVENT MULTIPLE PENDING REQUESTS
    # --------------------------------------------------------

    with get_payment_connection() as conn:

        existing_pending = conn.execute(
            """
            SELECT id
            FROM payment_requests
            WHERE user_id = ?
            AND status = 'Pending'
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()


        if existing_pending:

            return (
                False,
                "You already have a payment pending verification.",
            )


        # ----------------------------------------------------
        # SAVE REQUEST
        # ----------------------------------------------------

        try:

            conn.execute(
                """
                INSERT INTO payment_requests (
                    user_id,
                    plan_key,
                    plan_name,
                    amount,
                    validity_days,
                    transaction_id,
                    payer_name,
                    status,
                    submitted_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    plan_key,
                    plan["name"],
                    plan["price"],
                    plan["days"],
                    transaction_id,
                    payer_name,
                    "Pending",
                    datetime.now().isoformat(
                        timespec="seconds"
                    ),
                ),
            )

            conn.commit()


        except sqlite3.IntegrityError:

            return (
                False,
                "This UTR / Transaction ID has already been submitted.",
            )


    return (
        True,
        "Payment submitted successfully and is pending verification.",
    )


# ============================================================
# GET USER PAYMENT REQUESTS
# ============================================================

def get_user_payment_requests(
    user_id: int,
):

    init_payment_db()

    with get_payment_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM payment_requests
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,),
        ).fetchall()


    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# LATEST USER PAYMENT
# ============================================================

def get_latest_payment_request(
    user_id: int,
):

    init_payment_db()

    with get_payment_connection() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM payment_requests
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()


    if not row:
        return None


    return dict(row)


# ============================================================
# ALL PAYMENT REQUESTS
# ============================================================

def get_all_payment_requests(
    status=None,
):

    init_payment_db()


    with get_payment_connection() as conn:

        if status:

            rows = conn.execute(
                """
                SELECT
                    payment_requests.*,
                    users.name AS user_name,
                    users.email AS user_email

                FROM payment_requests

                JOIN users
                    ON users.id =
                    payment_requests.user_id

                WHERE payment_requests.status = ?

                ORDER BY payment_requests.id DESC
                """,
                (status,),
            ).fetchall()

        else:

            rows = conn.execute(
                """
                SELECT
                    payment_requests.*,
                    users.name AS user_name,
                    users.email AS user_email

                FROM payment_requests

                JOIN users
                    ON users.id =
                    payment_requests.user_id

                ORDER BY payment_requests.id DESC
                """
            ).fetchall()


    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# APPROVE PAYMENT
# ============================================================

def approve_payment(
    payment_id: int,
    admin_note: str = "",
):
    """
    Approve payment and activate selected Pro plan.
    """

    init_payment_db()


    with get_payment_connection() as conn:

        payment = conn.execute(
            """
            SELECT *
            FROM payment_requests
            WHERE id = ?
            """,
            (payment_id,),
        ).fetchone()


    if not payment:

        return (
            False,
            "Payment request not found.",
        )


    if payment["status"] != "Pending":

        return (
            False,
            f"Payment is already {payment['status']}.",
        )


    # --------------------------------------------------------
    # ACTIVATE PRO FIRST
    # --------------------------------------------------------

    success, message = activate_pro_subscription(
        payment["user_id"],
        payment["plan_key"],
    )


    if not success:

        return (
            False,
            message,
        )


    # --------------------------------------------------------
    # MARK PAYMENT APPROVED
    # --------------------------------------------------------

    with get_payment_connection() as conn:

        conn.execute(
            """
            UPDATE payment_requests

            SET
                status = 'Approved',
                reviewed_at = ?,
                admin_note = ?

            WHERE id = ?
            """,
            (
                datetime.now().isoformat(
                    timespec="seconds"
                ),
                (
                    admin_note
                    or ""
                ).strip(),
                payment_id,
            ),
        )

        conn.commit()


    return (
        True,
        message,
    )


# ============================================================
# REJECT PAYMENT
# ============================================================

def reject_payment(
    payment_id: int,
    admin_note: str = "",
):
    """
    Reject payment.

    Does NOT activate Pro.
    """

    init_payment_db()


    with get_payment_connection() as conn:

        payment = conn.execute(
            """
            SELECT *
            FROM payment_requests
            WHERE id = ?
            """,
            (payment_id,),
        ).fetchone()


        if not payment:

            return (
                False,
                "Payment request not found.",
            )


        if payment["status"] != "Pending":

            return (
                False,
                f"Payment is already {payment['status']}.",
            )


        conn.execute(
            """
            UPDATE payment_requests

            SET
                status = 'Rejected',
                reviewed_at = ?,
                admin_note = ?

            WHERE id = ?
            """,
            (
                datetime.now().isoformat(
                    timespec="seconds"
                ),
                (
                    admin_note
                    or ""
                ).strip(),
                payment_id,
            ),
        )

        conn.commit()


    return (
        True,
        "Payment request rejected.",
    )


# ============================================================
# PAYMENT STATS
# ============================================================

def get_payment_stats():

    init_payment_db()


    with get_payment_connection() as conn:

        total = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM payment_requests
            """
        ).fetchone()["count"]


        pending = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM payment_requests
            WHERE status = 'Pending'
            """
        ).fetchone()["count"]


        approved = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM payment_requests
            WHERE status = 'Approved'
            """
        ).fetchone()["count"]


        rejected = conn.execute(
            """
            SELECT COUNT(*) AS count
            FROM payment_requests
            WHERE status = 'Rejected'
            """
        ).fetchone()["count"]


        revenue = conn.execute(
            """
            SELECT COALESCE(
                SUM(amount),
                0
            ) AS revenue

            FROM payment_requests

            WHERE status = 'Approved'
            """
        ).fetchone()["revenue"]


    return {
        "total": int(total),
        "pending": int(pending),
        "approved": int(approved),
        "rejected": int(rejected),
        "revenue": int(revenue),
    }


# ============================================================
# INITIALIZE
# ============================================================

init_payment_db()