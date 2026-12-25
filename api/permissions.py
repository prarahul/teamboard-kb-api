from rest_framework.permissions import BasePermission

from .models import Company


# ============================================================
# CUSTOM ADMIN PERMISSION
# ============================================================

class IsAdminUser(BasePermission):

    message = "Only administrators can access this endpoint."

    def has_permission(self, request, view):  # pyright: ignore[reportIncompatibleMethodOverride]

        # Verify user authentication
        if not request.user.is_authenticated:
            return False

        # Verify company profile exists
        if not hasattr(request.user, "company"):
            return False

        # Verify administrator role
        return request.user.company.role == Company.Role.ADMIN