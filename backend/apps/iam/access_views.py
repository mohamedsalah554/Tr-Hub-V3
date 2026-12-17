from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.iam.authorization import get_user_iam_context


class CurrentIAMAccessView(APIView):
    """Expose only the authenticated account's effective IAM access summary."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        membership, permissions = get_user_iam_context(request.user)
        membership_data = None
        if membership is not None:
            membership_data = {
                "status": membership.status,
                "position": {
                    "code": membership.position.code,
                    "name_ar": membership.position.name_ar,
                    "name_en": membership.position.name_en,
                },
                "roles": list(
                    membership.role_assignments.filter(
                        revoked_at__isnull=True, role__is_active=True
                    ).order_by("role__code").values_list("role__code", flat=True)
                ),
            }
        return Response({
            "user_id": request.user.pk,
            "is_platform_super_admin": request.user.is_platform_super_admin,
            "membership": membership_data,
            "permissions": sorted(permissions),
        })
