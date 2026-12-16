
import pytest

from app.authorization import UserContext
from app.config import settings
from app.entra_identity import map_entra_claims


def test_employee_identity_maps_to_emp001():
    claims = {
        "oid": settings.entra_employee_object_id,
        "roles": ["HR.Employee"],
    }

    user = map_entra_claims(claims)

    assert user == UserContext(
        user_id="EMP001",
        role="employee",
    )


def test_admin_identity_maps_to_emp002():
    claims = {
        "oid": settings.entra_admin_object_id,
        "roles": ["HR.Admin"],
    }

    user = map_entra_claims(claims)

    assert user == UserContext(
        user_id="EMP002",
        role="hr_admin",
    )


def test_employee_cannot_claim_admin_role():
    claims = {
        "oid": settings.entra_employee_object_id,
        "roles": ["HR.Admin"],
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)


def test_unknown_identity_is_rejected():
    claims = {
        "oid": "00000000-0000-0000-0000-000000000000",
        "roles": ["HR.Employee"],
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)

def test_admin_cannot_claim_employee_role():
    claims = {
        "oid": settings.entra_admin_object_id,
        "roles": ["HR.Employee"],
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)

def test_missing_object_id_is_rejected():
    claims = {
        "roles": ["HR.Employee"],
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)


def test_roles_as_string_are_rejected():
    claims = {
        "oid": settings.entra_employee_object_id,
        "roles": "HR.Employee",
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)


def test_employee_cannot_claim_multiple_roles():
    claims = {
        "oid": settings.entra_employee_object_id,
        "roles": ["HR.Employee", "HR.Admin"],
    }

    with pytest.raises(PermissionError):
        map_entra_claims(claims)



def test_employee_with_unexpected_extra_role_is_rejected():
    claims = {
        "oid": settings.entra_employee_object_id,
        "roles": ["HR.Employee", "Unexpected.Role"],
    }
    with pytest.raises(PermissionError):
        map_entra_claims(claims)
