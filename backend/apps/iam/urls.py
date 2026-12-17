from django.urls import path

from apps.iam.access_views import CurrentIAMAccessView
from apps.iam.bootstrap_views import FirstCommitteeAdminBootstrapView
from apps.iam.policy_views import (
    MembershipPermissionGrantDetailView,
    MembershipPermissionGrantListView,
    RoleCustomizationDetailView,
    RoleCustomizationListView,
)
from apps.iam.views import (
    MemberAccountActionView,
    MemberAccountsView,
    MemberRoleChangeView,
    MembershipListView,
    OrganizationalPositionsView,
)

urlpatterns = [
    path("committee-admin/bootstrap/", FirstCommitteeAdminBootstrapView.as_view(), name="committee-admin-bootstrap"),
    path("access/me/", CurrentIAMAccessView.as_view(), name="current-iam-access"),
    path("accounts/", MemberAccountsView.as_view(), name="member-accounts"),
    path("memberships/", MembershipListView.as_view(), name="membership-list"),
    path("accounts/<int:user_id>/change-role/", MemberRoleChangeView.as_view(), name="member-role-change"),
    path(
        "accounts/<int:user_id>/<str:action>/",
        MemberAccountActionView.as_view(),
        name="member-account-action",
    ),
    path("roles/<str:role_code>/permissions/", RoleCustomizationListView.as_view(), name="role-customization-list"),
    path("roles/<str:role_code>/permissions/<str:permission_code>/", RoleCustomizationDetailView.as_view(), name="role-customization-detail"),
    path("memberships/<int:membership_id>/permission-grants/", MembershipPermissionGrantListView.as_view(), name="membership-permission-grant-list"),
    path("memberships/<int:membership_id>/permission-grants/<int:grant_id>/", MembershipPermissionGrantDetailView.as_view(), name="membership-permission-grant-detail"),
    path("positions/", OrganizationalPositionsView.as_view(), name="organizational-positions"),
]
