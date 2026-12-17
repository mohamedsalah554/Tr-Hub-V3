from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/accounts/", include("apps.accounts.urls")),
    path("api/iam/", include("apps.iam.urls")),
    path("api/foundation/", include("apps.foundation.urls")),
    path("api/auditlog/", include("apps.auditlog.urls")),
]
