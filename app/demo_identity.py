import os

from app.authorization import UserContext

ALLOWED_ROLES = {"employee", "manager", "hr_admin"}


def load_demo_user() -> UserContext:
    """Load a server-configured identity for local demonstration only."""

    user_id = os.getenv("DEMO_USER_ID", "EMP001")
    role = os.getenv("DEMO_USER_ROLE", "employee")

    if role not in ALLOWED_ROLES:
        raise ValueError("Invalid demo user role")

    if not user_id or not user_id.isalnum():
        raise ValueError("Invalid demo user ID")

    return UserContext(
        user_id=user_id,
        role=role,
    )