"""
Role-based rules (assumptions documented in README):

- viewer: dashboard summaries and health only; no raw financial rows or user APIs.
- analyst: read financial records and all dashboard analytics; cannot mutate data or manage users.
- admin: full CRUD on records and users, including role assignment.
"""

from enum import Enum

from fastapi import Depends, HTTPException, status

from app.api.deps import get_current_active_user
from app.models.user import User, UserRole


class Permission(str, Enum):
    read_dashboard = "read_dashboard"
    read_records = "read_records"
    write_records = "write_records"
    manage_users = "manage_users"


ROLE_PERMISSIONS: dict[UserRole, frozenset[Permission]] = {
    UserRole.viewer: frozenset({Permission.read_dashboard}),
    UserRole.analyst: frozenset(
        {Permission.read_dashboard, Permission.read_records}
    ),
    UserRole.admin: frozenset(
        {
            Permission.read_dashboard,
            Permission.read_records,
            Permission.write_records,
            Permission.manage_users,
        }
    ),
}


def require_permissions(*needed: Permission):
    def checker(
        user: User = Depends(get_current_active_user),
    ) -> User:
        allowed = ROLE_PERMISSIONS.get(user.role, frozenset())
        missing = [p for p in needed if p not in allowed]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "message": "Insufficient permissions for this action",
                    "required": [p.value for p in needed],
                    "role": user.role.value,
                },
            )
        return user

    return checker


def require_roles(*roles: UserRole):
    def checker(user: User = Depends(get_current_active_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "message": "This endpoint requires a specific role",
                    "allowed_roles": [r.value for r in roles],
                    "your_role": user.role.value,
                },
            )
        return user

    return checker
