from dataclasses import dataclass


@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: str


# Demo access rules.
# These are local practice identities, not production authentication.
ROLE_PERMISSIONS = {
    "employee": {"own_leave_summary"},
    "manager": {"team_leave_summary", "own_leave_summary"},
    "hr_admin": {
        "team_leave_summary",
        "own_leave_summary",
        "company_leave_summary",
    },
}


def authorize_query(user: UserContext, query_type: str) -> None:
    """Reject a query if the user's role lacks permission."""

    allowed_queries = ROLE_PERMISSIONS.get(user.role, set())

    if query_type not in allowed_queries:
        raise PermissionError(
            f"User role '{user.role}' cannot access '{query_type}'"
        )