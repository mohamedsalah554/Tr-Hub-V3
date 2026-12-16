from django.contrib.auth import logout
from django.http import JsonResponse


class AccountSecurityMiddleware:
    """Enforce session-version revocation and mandatory first-login password changes."""

    SESSION_VERSION_KEY = "accounts_session_version"
    PASSWORD_CHANGE_ALLOWED_PATHS = {
        "/api/accounts/csrf/",
        "/api/accounts/login/",
        "/api/accounts/logout/",
        "/api/accounts/change-password/",
        "/api/accounts/me/",
    }

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated:
            stored_version = request.session.get(self.SESSION_VERSION_KEY)
            if stored_version != user.session_version:
                logout(request)
                return JsonResponse(
                    {
                        "detail": "Your session has expired. Please log in again.",
                        "code": "SESSION_REVOKED",
                    },
                    status=401,
                )

            if (
                user.must_change_password
                and request.path_info not in self.PASSWORD_CHANGE_ALLOWED_PATHS
            ):
                return JsonResponse(
                    {
                        "detail": "You must change your temporary password before continuing.",
                        "code": "PASSWORD_CHANGE_REQUIRED",
                    },
                    status=403,
                )

        return self.get_response(request)
