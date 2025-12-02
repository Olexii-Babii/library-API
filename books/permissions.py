from rest_framework import permissions

class IsAdminUserOrUnauthenticatedReadOnly(permissions.BasePermission):

    def has_permission(self, request, view):
        return bool(
            view.action == "list"
        ) or (
            request.user.is_staff and request.user
        )