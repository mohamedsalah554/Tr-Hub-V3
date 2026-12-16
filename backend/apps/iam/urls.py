from django.urls import path

from apps.iam.bootstrap_views import FirstCommitteeAdminBootstrapView
from apps.iam.views import (
    MemberAccountActionView,
    MemberAccountsView,
    OrganizationalPositionsView,
)

urlpatterns = [
    path("committee-admin/bootstrap/", FirstCommitteeAdminBootstrapView.as_view(), name="committee-admin-bootstrap"),
    path("accounts/", MemberAccountsView.as_view(), name="member-accounts"),
    path(
        "accounts/<int:user_id>/<str:action>/",
        MemberAccountActionView.as_view(),
        name="member-account-action",
    ),
    path("positions/", OrganizationalPositionsView.as_view(), name="organizational-positions"),
]
