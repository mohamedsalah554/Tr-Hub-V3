from rest_framework.permissions import BasePermission

from apps.iam.authorization import has_iam_permission


class HasIAMPermission(BasePermission):
    """Enforce a view-declared permission using current persisted IAM assignments."""

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        required = None
        resolver = getattr(view, "get_required_permission", None)
        if callable(resolver):
            required = resolver(request)
        else:
            required = getattr(view, "required_permission", None)
        if not required:
            return False
        return has_iam_permission(request.user, required)
