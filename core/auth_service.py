"""
CareerLens AI - Authentication, Usage & Subscription Service

Handles:
- User registration
- Secure password hashing
- Login
- Free / Pro plans
- Persistent free-tier usage
- 30 / 60 / 90 day Pro subscriptions
- Automatic Pro expiry
"""

import sqlite3
import hashlib
import secrets

from pathlib import Path
from datetime import datetime, timedelta


# ============================================================
# DATABASE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "careerlens_users.db"


# ============================================================
# FREE PLAN LIMITS
# ============================================================

FREE_LIMITS = {
    "build_resume": 1,
    "resume_analyzer": 2,
    "jd_match": 1,
    "resume_studio": 1,
    "career_roadmap": 1,
    "interview_coach": 10,
    "career_assistant": 5,
}


UNLIMITED_FREE_FEATURES = {
    "skill_intelligence",
    "agent_activity",
}


FEATURE_NAMES = {
    "build_resume": "Build Resume",
    "resume_analyzer": "Resume Analyzer",
    "jd_match": "JD Match",
    "resume_studio": "AI Resume Studio",
    "career_roadmap": "Career Roadmap",
    "interview_coach": "Interview Coach",
    "career_assistant": "AI Career Assistant",
    "skill_intelligence": "Skill Intelligence",
    "agent_activity": "Agent Activity",
}


# ============================================================
# PRO PLANS
# ============================================================

PRO_PLANS = {
    "pro_1_month": {
        "name": "CareerLens Pro - 1 Month",
        "price": 149,
        "days": 30,
    },

    "pro_2_months": {
        "name": "CareerLens Pro - 2 Months",
        "price": 249,
        "days": 60,
    },

    "pro_3_months": {
        "name": "CareerLens Pro - 3 Months",
        "price": 349,
        "days": 90,
    },
}


# ============================================================
# CONNECTION
# ============================================================

def get_connection():
    """Create SQLite database connection."""

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# DATABASE INITIALIZATION + SAFE MIGRATION
# ============================================================

def init_auth_db():
    """
    Initialize CareerLens database.

    IMPORTANT:
    Existing users and feature usage are preserved.
    """

    with get_connection() as conn:

        # ----------------------------------------------------
        # USERS TABLE
        # ----------------------------------------------------

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                plan TEXT NOT NULL DEFAULT 'Free',
                created_at TEXT NOT NULL,
                last_login TEXT
            )
            """
        )


        # ----------------------------------------------------
        # SAFE MIGRATION
        # Add subscription columns to existing database
        # ----------------------------------------------------

        existing_columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }


        if "pro_plan_key" not in existing_columns:

            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN pro_plan_key TEXT
                """
            )


        if "pro_started_at" not in existing_columns:

            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN pro_started_at TEXT
                """
            )


        if "pro_expires_at" not in existing_columns:

            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN pro_expires_at TEXT
                """
            )


        # ----------------------------------------------------
        # FEATURE USAGE TABLE
        # ----------------------------------------------------

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feature_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                feature TEXT NOT NULL,
                usage_count INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT,
                UNIQUE(user_id, feature),
                FOREIGN KEY(user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )


        conn.commit()


# ============================================================
# PASSWORD SECURITY
# ============================================================

def hash_password(
    password: str,
    salt: str | None = None,
):
    """
    Hash password using PBKDF2-HMAC-SHA256.
    """

    if not salt:

        salt = secrets.token_hex(16)


    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200_000,
    ).hex()


    return password_hash, salt


def verify_password(
    password: str,
    stored_hash: str,
    salt: str,
):
    """Verify password."""

    calculated_hash, _ = hash_password(
        password,
        salt,
    )


    return secrets.compare_digest(
        calculated_hash,
        stored_hash,
    )


# ============================================================
# CREATE USER
# ============================================================

def create_user(
    name: str,
    email: str,
    password: str,
):
    """
    Create CareerLens user.

    Every new user starts with Free plan.
    """

    init_auth_db()


    name = (
        name
        or ""
    ).strip()


    email = (
        email
        or ""
    ).strip().lower()


    password = (
        password
        or ""
    )


    if len(name) < 2:

        return (
            False,
            "Please enter your full name.",
        )


    if (
        "@" not in email
        or "." not in email
    ):

        return (
            False,
            "Please enter a valid email address.",
        )


    if len(password) < 6:

        return (
            False,
            "Password must contain at least 6 characters.",
        )


    password_hash, salt = hash_password(
        password
    )


    try:

        with get_connection() as conn:

            cursor = conn.execute(
                """
                INSERT INTO users (
                    name,
                    email,
                    password_hash,
                    password_salt,
                    plan,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    password_hash,
                    salt,
                    "Free",
                    datetime.now().isoformat(
                        timespec="seconds"
                    ),
                ),
            )


            user_id = cursor.lastrowid


            # Initialize Free usage counters
            for feature in FREE_LIMITS:

                conn.execute(
                    """
                    INSERT OR IGNORE INTO feature_usage (
                        user_id,
                        feature,
                        usage_count,
                        updated_at
                    )
                    VALUES (?, ?, 0, ?)
                    """,
                    (
                        user_id,
                        feature,
                        datetime.now().isoformat(
                            timespec="seconds"
                        ),
                    ),
                )


            conn.commit()


        return (
            True,
            "Account created successfully.",
        )


    except sqlite3.IntegrityError:

        return (
            False,
            "An account with this email already exists.",
        )


# ============================================================
# SUBSCRIPTION EXPIRY CHECK
# ============================================================

def refresh_subscription_status(
    user_id: int,
):
    """
    Automatically expire Pro when expiry time passes.

    Returns:
        True if active Pro
        False otherwise
    """

    init_auth_db()


    with get_connection() as conn:

        user = conn.execute(
            """
            SELECT
                plan,
                pro_expires_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()


        if not user:

            return False


        if user["plan"] != "Pro":

            return False


        expiry_value = user["pro_expires_at"]


        # Legacy Pro user without expiry:
        # treat as Free rather than unlimited forever.
        if not expiry_value:

            conn.execute(
                """
                UPDATE users
                SET
                    plan = 'Free',
                    pro_plan_key = NULL,
                    pro_started_at = NULL,
                    pro_expires_at = NULL
                WHERE id = ?
                """,
                (user_id,),
            )

            conn.commit()

            return False


        try:

            expiry = datetime.fromisoformat(
                expiry_value
            )

        except Exception:

            return False


        now = datetime.now()


        if now >= expiry:

            conn.execute(
                """
                UPDATE users
                SET
                    plan = 'Free',
                    pro_plan_key = NULL,
                    pro_started_at = NULL,
                    pro_expires_at = NULL
                WHERE id = ?
                """,
                (user_id,),
            )

            conn.commit()

            return False


        return True


# ============================================================
# LOGIN
# ============================================================

def authenticate_user(
    email: str,
    password: str,
):
    """Authenticate CareerLens user."""

    init_auth_db()


    email = (
        email
        or ""
    ).strip().lower()


    with get_connection() as conn:

        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()


        if not user:

            return None


        if not verify_password(
            password,
            user["password_hash"],
            user["password_salt"],
        ):

            return None


        conn.execute(
            """
            UPDATE users
            SET last_login = ?
            WHERE id = ?
            """,
            (
                datetime.now().isoformat(
                    timespec="seconds"
                ),
                user["id"],
            ),
        )


        # Existing users automatically get usage rows
        for feature in FREE_LIMITS:

            conn.execute(
                """
                INSERT OR IGNORE INTO feature_usage (
                    user_id,
                    feature,
                    usage_count,
                    updated_at
                )
                VALUES (?, ?, 0, ?)
                """,
                (
                    user["id"],
                    feature,
                    datetime.now().isoformat(
                        timespec="seconds"
                    ),
                ),
            )


        conn.commit()


    # Check whether Pro expired
    refresh_subscription_status(
        user["id"]
    )


    return get_user_by_id(
        user["id"]
    )


# ============================================================
# USER LOOKUP
# ============================================================

def get_user_by_id(
    user_id: int,
):

    init_auth_db()


    # Automatically refresh expired subscription
    refresh_subscription_status(
        user_id
    )


    with get_connection() as conn:

        user = conn.execute(
            """
            SELECT
                id,
                name,
                email,
                plan,
                created_at,
                last_login,
                pro_plan_key,
                pro_started_at,
                pro_expires_at
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()


    if not user:

        return None


    return dict(user)


def get_user_by_email(
    email: str,
):

    init_auth_db()


    email = (
        email
        or ""
    ).strip().lower()


    with get_connection() as conn:

        user = conn.execute(
            """
            SELECT id
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()


    if not user:

        return None


    return get_user_by_id(
        user["id"]
    )


# ============================================================
# PRO PLAN INFORMATION
# ============================================================

def get_pro_plans():
    """Return available CareerLens Pro plans."""

    return PRO_PLANS.copy()


def get_pro_plan(
    plan_key: str,
):
    """Return selected Pro plan."""

    return PRO_PLANS.get(
        plan_key
    )


# ============================================================
# ACTIVATE PRO
# ============================================================

def activate_pro_subscription(
    user_id: int,
    plan_key: str,
):
    """
    Activate CareerLens Pro.

    IMPORTANT:
    This should later be called ONLY after admin
    approves the user's payment.

    Returns:
        success, message
    """

    init_auth_db()


    plan_data = PRO_PLANS.get(
        plan_key
    )


    if not plan_data:

        return (
            False,
            "Invalid CareerLens Pro plan.",
        )


    now = datetime.now()


    # --------------------------------------------------------
    # CHECK CURRENT ACTIVE SUBSCRIPTION
    # --------------------------------------------------------

    current_user = get_user_by_id(
        user_id
    )


    if not current_user:

        return (
            False,
            "User not found.",
        )


    current_expiry = None


    if (
        current_user.get("plan") == "Pro"
        and current_user.get("pro_expires_at")
    ):

        try:

            current_expiry = datetime.fromisoformat(
                current_user["pro_expires_at"]
            )

        except Exception:

            current_expiry = None


    # --------------------------------------------------------
    # EXTEND EXISTING ACTIVE PRO
    # --------------------------------------------------------

    if (
        current_expiry
        and current_expiry > now
    ):

        start_date = now

        expiry_date = (
            current_expiry
            + timedelta(
                days=plan_data["days"]
            )
        )

    # --------------------------------------------------------
    # NEW PRO
    # --------------------------------------------------------

    else:

        start_date = now

        expiry_date = (
            now
            + timedelta(
                days=plan_data["days"]
            )
        )


    with get_connection() as conn:

        conn.execute(
            """
            UPDATE users
            SET
                plan = 'Pro',
                pro_plan_key = ?,
                pro_started_at = ?,
                pro_expires_at = ?
            WHERE id = ?
            """,
            (
                plan_key,
                start_date.isoformat(
                    timespec="seconds"
                ),
                expiry_date.isoformat(
                    timespec="seconds"
                ),
                user_id,
            ),
        )


        conn.commit()


    return (
        True,
        (
            f"{plan_data['name']} activated successfully. "
            f"Valid until "
            f"{expiry_date.strftime('%d %b %Y')}."
        ),
    )


# ============================================================
# CANCEL / EXPIRE PRO
# ============================================================

def deactivate_pro_subscription(
    user_id: int,
):
    """Return user to Free plan."""

    init_auth_db()


    with get_connection() as conn:

        conn.execute(
            """
            UPDATE users
            SET
                plan = 'Free',
                pro_plan_key = NULL,
                pro_started_at = NULL,
                pro_expires_at = NULL
            WHERE id = ?
            """,
            (user_id,),
        )


        conn.commit()


    return True


# ============================================================
# LEGACY PLAN UPDATE
# ============================================================

def update_user_plan(
    user_id: int,
    plan: str,
):
    """
    Compatibility function.

    Free:
        immediately returns user to Free.

    Pro:
        should NOT normally be used because Pro now requires
        a selected subscription duration.
    """

    plan = str(
        plan
    ).strip().title()


    if plan == "Free":

        return deactivate_pro_subscription(
            user_id
        )


    if plan == "Pro":

        # Default compatibility:
        # activate 30-day Pro.
        success, _ = activate_pro_subscription(
            user_id,
            "pro_1_month",
        )

        return success


    return False


# ============================================================
# IS PRO
# ============================================================

def is_pro_user(
    user_id: int,
):
    """
    Return True ONLY when Pro subscription is active
    and has not expired.
    """

    return refresh_subscription_status(
        user_id
    )


# ============================================================
# SUBSCRIPTION STATUS
# ============================================================

def get_subscription_status(
    user_id: int,
):
    """
    Return complete subscription information.
    """

    user = get_user_by_id(
        user_id
    )


    if not user:

        return {
            "plan": "Unknown",
            "is_pro": False,
            "plan_key": None,
            "plan_name": None,
            "started_at": None,
            "expires_at": None,
            "days_remaining": 0,
        }


    if user["plan"] != "Pro":

        return {
            "plan": "Free",
            "is_pro": False,
            "plan_key": None,
            "plan_name": "CareerLens Free",
            "started_at": None,
            "expires_at": None,
            "days_remaining": 0,
        }


    plan_key = user.get(
        "pro_plan_key"
    )


    plan_data = PRO_PLANS.get(
        plan_key,
        {},
    )


    expiry = None


    if user.get(
        "pro_expires_at"
    ):

        try:

            expiry = datetime.fromisoformat(
                user["pro_expires_at"]
            )

        except Exception:

            expiry = None


    days_remaining = 0


    if expiry:

        remaining_seconds = (
            expiry
            - datetime.now()
        ).total_seconds()


        if remaining_seconds > 0:

            days_remaining = max(
                1,
                int(
                    (
                        remaining_seconds
                        + 86399
                    )
                    // 86400
                ),
            )


    return {
        "plan": "Pro",
        "is_pro": True,
        "plan_key": plan_key,
        "plan_name": plan_data.get(
            "name",
            "CareerLens Pro",
        ),
        "started_at": user.get(
            "pro_started_at"
        ),
        "expires_at": user.get(
            "pro_expires_at"
        ),
        "days_remaining": days_remaining,
    }


# ============================================================
# FEATURE LIMIT
# ============================================================

def get_feature_limit(
    feature: str,
):

    if feature in UNLIMITED_FREE_FEATURES:

        return None


    return FREE_LIMITS.get(
        feature
    )


# ============================================================
# FEATURE USAGE
# ============================================================

def get_feature_usage(
    user_id: int,
    feature: str,
):

    init_auth_db()


    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT usage_count
            FROM feature_usage
            WHERE user_id = ?
            AND feature = ?
            """,
            (
                user_id,
                feature,
            ),
        ).fetchone()


    if not row:

        return 0


    return int(
        row["usage_count"]
        or 0
    )


# ============================================================
# REMAINING FREE USAGE
# ============================================================

def get_remaining_usage(
    user_id: int,
    feature: str,
):

    if is_pro_user(
        user_id
    ):

        return None


    limit = get_feature_limit(
        feature
    )


    if limit is None:

        return None


    used = get_feature_usage(
        user_id,
        feature,
    )


    return max(
        limit - used,
        0,
    )


# ============================================================
# CAN USE FEATURE
# ============================================================

def can_use_feature(
    user_id: int,
    feature: str,
):

    # Active Pro = unlimited
    if is_pro_user(
        user_id
    ):

        return True


    if feature in UNLIMITED_FREE_FEATURES:

        return True


    limit = FREE_LIMITS.get(
        feature
    )


    if limit is None:

        return True


    used = get_feature_usage(
        user_id,
        feature,
    )


    return used < limit


# ============================================================
# INCREMENT USAGE
# ============================================================

def increment_feature_usage(
    user_id: int,
    feature: str,
    amount: int = 1,
):
    """
    Consume Free credits.

    Active Pro users do not consume Free credits.
    """

    init_auth_db()


    # Pro = unlimited
    if is_pro_user(
        user_id
    ):

        return True


    if feature in UNLIMITED_FREE_FEATURES:

        return True


    if feature not in FREE_LIMITS:

        return True


    amount = max(
        int(amount),
        1,
    )


    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO feature_usage (
                user_id,
                feature,
                usage_count,
                updated_at
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(user_id, feature)
            DO UPDATE SET
                usage_count =
                    feature_usage.usage_count
                    + excluded.usage_count,

                updated_at =
                    excluded.updated_at
            """,
            (
                user_id,
                feature,
                amount,
                datetime.now().isoformat(
                    timespec="seconds"
                ),
            ),
        )


        conn.commit()


    return True


# ============================================================
# FEATURE STATUS
# ============================================================

def get_feature_status(
    user_id: int,
    feature: str,
):
    """
    Return feature access status.
    """

    user = get_user_by_id(
        user_id
    )


    feature_name = FEATURE_NAMES.get(
        feature,
        feature,
    )


    if not user:

        return {
            "allowed": False,
            "feature": feature,
            "feature_name": feature_name,
            "plan": "Unknown",
            "used": 0,
            "limit": 0,
            "remaining": 0,
            "message": "Please sign in to continue.",
        }


    # --------------------------------------------------------
    # ACTIVE PRO
    # --------------------------------------------------------

    if is_pro_user(
        user_id
    ):

        subscription = get_subscription_status(
            user_id
        )


        return {
            "allowed": True,
            "feature": feature,
            "feature_name": feature_name,
            "plan": "Pro",
            "used": get_feature_usage(
                user_id,
                feature,
            ),
            "limit": None,
            "remaining": None,
            "message": (
                "Unlimited with CareerLens Pro."
            ),
            "subscription": subscription,
        }


    # --------------------------------------------------------
    # FREE UNLIMITED FEATURE
    # --------------------------------------------------------

    limit = get_feature_limit(
        feature
    )


    if limit is None:

        return {
            "allowed": True,
            "feature": feature,
            "feature_name": feature_name,
            "plan": "Free",
            "used": 0,
            "limit": None,
            "remaining": None,
            "message": "Included with CareerLens Free.",
        }


    # --------------------------------------------------------
    # LIMITED FREE FEATURE
    # --------------------------------------------------------

    used = get_feature_usage(
        user_id,
        feature,
    )


    remaining = max(
        limit - used,
        0,
    )


    allowed = (
        remaining > 0
    )


    if allowed:

        message = (
            f"{remaining} free "
            f"{'use' if remaining == 1 else 'uses'} "
            f"remaining."
        )

    else:

        message = (
            "Your free limit has been reached. "
            "Upgrade to CareerLens Pro to continue."
        )


    return {
        "allowed": allowed,
        "feature": feature,
        "feature_name": feature_name,
        "plan": "Free",
        "used": used,
        "limit": limit,
        "remaining": remaining,
        "message": message,
    }


# ============================================================
# ALL FEATURE USAGE
# ============================================================

def get_all_feature_usage(
    user_id: int,
):

    results = {}


    for feature in FREE_LIMITS:

        results[feature] = get_feature_status(
            user_id,
            feature,
        )


    for feature in UNLIMITED_FREE_FEATURES:

        results[feature] = get_feature_status(
            user_id,
            feature,
        )


    return results


# ============================================================
# INITIALIZE DATABASE
# ============================================================

init_auth_db()