import pytest

from app.authorization import UserContext, authorize_query


def test_employee_can_access_own_leave():
    user = UserContext("EMP001", "employee")

    authorize_query(user, "own_leave_summary")


def test_employee_cannot_access_company_data():
    user = UserContext("EMP001", "employee")

    with pytest.raises(PermissionError):
        authorize_query(user, "company_leave_summary")


def test_unknown_role_is_denied():
    user = UserContext("USER001", "unknown")

    with pytest.raises(PermissionError):
        authorize_query(user, "own_leave_summary")


def test_manager_can_access_team_leave():
    user = UserContext("MGR001", "manager")

    authorize_query(user, "team_leave_summary")

def test_employee_cannot_access_team_leave():
    user = UserContext("EMP001", "employee")

    with pytest.raises(PermissionError):
        authorize_query(user, "team_leave_summary")

def test_employee_cannot_access_unknown_query_type():
    user = UserContext("EMP001", "employee")

    with pytest.raises(PermissionError):
        authorize_query(user, "export_all_employee_records")