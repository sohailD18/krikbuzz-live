from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Checks the role in the database, not in the token,
    so demoting an admin takes effect immediately."""

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.role == "admin")