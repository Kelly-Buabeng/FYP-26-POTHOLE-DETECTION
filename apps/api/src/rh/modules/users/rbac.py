"""Role and permission codes and the default role -> permission mapping.

These are the codes stored in ``roles.code`` / ``permissions.code`` and seeded by
``python -m rh.seed``. Use the enums instead of string literals in code::

    from rh.modules.auth.dependencies import require_permissions
    from rh.modules.users.rbac import PermissionCode

    @router.get("", dependencies=[Depends(require_permissions(PermissionCode.REPORTS_READ_ALL))])
"""

from __future__ import annotations

from enum import StrEnum


class RoleCode(StrEnum):
    CITIZEN = "citizen"
    AUTHORITY_OFFICER = "authority_officer"
    SUPERVISOR = "supervisor"
    ADMINISTRATOR = "administrator"


class PermissionCode(StrEnum):
    REPORTS_CREATE = "reports:create"
    REPORTS_READ_OWN = "reports:read_own"
    REPORTS_READ_AGENCY = "reports:read_agency"
    REPORTS_READ_ALL = "reports:read_all"
    REPORTS_ASSIGN = "reports:assign"
    REPORTS_UPDATE_STATUS = "reports:update_status"
    USERS_READ_ALL = "users:read_all"
    USERS_MANAGE = "users:manage"
    AGENCIES_MANAGE = "agencies:manage"
    CATEGORIES_MANAGE = "categories:manage"
    AUDIT_READ = "audit:read"


ROLE_DEFINITIONS: dict[RoleCode, tuple[str, str]] = {
    RoleCode.CITIZEN: ("Citizen", "Member of the public who submits and tracks reports."),
    RoleCode.AUTHORITY_OFFICER: (
        "Authority officer",
        "Agency staff member who reviews and works on reports assigned to their agency.",
    ),
    RoleCode.SUPERVISOR: (
        "Supervisor",
        "Agency supervisor who also assigns reports to teams and officers.",
    ),
    RoleCode.ADMINISTRATOR: ("Administrator", "Platform administrator with full access."),
}

PERMISSION_DESCRIPTIONS: dict[PermissionCode, str] = {
    PermissionCode.REPORTS_CREATE: "Submit new reports.",
    PermissionCode.REPORTS_READ_OWN: "Read reports you submitted.",
    PermissionCode.REPORTS_READ_AGENCY: "Read reports assigned to your agency.",
    PermissionCode.REPORTS_READ_ALL: "Read every report.",
    PermissionCode.REPORTS_ASSIGN: "Assign reports to agencies, teams and officers.",
    PermissionCode.REPORTS_UPDATE_STATUS: "Change the status of reports.",
    PermissionCode.USERS_READ_ALL: "Read every user account.",
    PermissionCode.USERS_MANAGE: "Create, update, deactivate users and change their roles.",
    PermissionCode.AGENCIES_MANAGE: "Manage agencies, teams and memberships.",
    PermissionCode.CATEGORIES_MANAGE: "Manage report categories.",
    PermissionCode.AUDIT_READ: "Read the audit log.",
}

_CITIZEN = frozenset({PermissionCode.REPORTS_CREATE, PermissionCode.REPORTS_READ_OWN})
_OFFICER = _CITIZEN | {PermissionCode.REPORTS_READ_AGENCY, PermissionCode.REPORTS_UPDATE_STATUS}
_SUPERVISOR = _OFFICER | {PermissionCode.REPORTS_ASSIGN}

#: Authoritative mapping applied by the seed (stale grants on these roles are removed).
DEFAULT_ROLE_PERMISSIONS: dict[RoleCode, frozenset[PermissionCode]] = {
    RoleCode.CITIZEN: _CITIZEN,
    RoleCode.AUTHORITY_OFFICER: _OFFICER,
    RoleCode.SUPERVISOR: _SUPERVISOR,
    RoleCode.ADMINISTRATOR: frozenset(PermissionCode),
}
