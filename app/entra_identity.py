
from mcp.server.auth.middleware.auth_context import get_access_token

from app.authorization import UserContext
from app.config import settings


def map_entra_claims(claims: dict) -> UserContext:
    """Map a verified Entra identity to an internal employee identity."""

    if not isinstance(claims, dict):
        raise PermissionError("Invalid authenticated identity")

    object_id = claims.get("oid")
    roles = claims.get("roles", [])

    if not isinstance(object_id, str) or not object_id:
        raise PermissionError("Missing Entra object ID")

    if not isinstance(roles, list) or not all(
        isinstance(role, str) for role in roles
    ):
        raise PermissionError("Invalid Entra roles")

    recognized_roles = {
        role
        for role in roles
        if role in {"HR.Employee", "HR.Manager", "HR.Admin"}
    }

    if object_id.lower() == settings.entra_employee_object_id.lower():
        if recognized_roles != {"HR.Employee"}:
            raise PermissionError("Employee identity or role mismatch")

        return UserContext(
            user_id="EMP001",
            role="employee",
        )

    if object_id.lower() == settings.entra_admin_object_id.lower():
        if recognized_roles != {"HR.Admin"}:
            raise PermissionError("HR Admin identity or role mismatch")

        return UserContext(
            user_id="EMP002",
            role="hr_admin",
        )

    raise PermissionError("Entra identity is not authorized")


def get_authenticated_user() -> UserContext:
    """Get the verified caller from the MCP authentication context."""

    access_token = get_access_token()

    if access_token is None:
        raise PermissionError("Authentication is required")

    if not access_token.claims:
        raise PermissionError("Verified identity claims are unavailable")

    return map_entra_claims(access_token.claims)
