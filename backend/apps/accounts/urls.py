from django.urls import path

from apps.accounts.views import (
    ChangePasswordView,
    CurrentUserView,
    LoginView,
    LogoutView,
    csrf_token,
)

urlpatterns = [
    path("csrf/", csrf_token, name="csrf-token"),
    path("login/", LoginView.as_view(), name="login"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
]
