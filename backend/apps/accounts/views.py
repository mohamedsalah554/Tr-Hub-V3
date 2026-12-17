from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.auditlog.services import record_event


@ensure_csrf_cookie
def csrf_token(request):
    return JsonResponse({"csrfToken": get_token(request)})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]

    def post(self, request):
        username_value = request.data.get("username", "")
        password = request.data.get("password", "")
        if not isinstance(username_value, str) or not isinstance(password, str):
            return Response({"detail": "Username and password are required."}, status=400)

        username = username_value.strip()
        if not username or not password:
            return Response({"detail": "Username and password are required."}, status=400)

        user = authenticate(request=request, username=username, password=password)
        if user is None or not user.is_active:
            return Response({"detail": "Invalid username or password."}, status=400)

        # Persist the authenticated session and its audit event atomically.
        with transaction.atomic():
            login(request, user)
            request.session["accounts_session_version"] = user.session_version
            # SessionMiddleware normally saves after the view returns. Persist now
            # so the DB-backed session row rolls back if audit persistence fails.
            request.session.save()
            request.session.modified = False
            record_event(
                event_code="auth.login.succeeded",
                actor=user,
                target_type="account",
                target_id=user.pk,
                request=request,
            )
        return Response({"user": LoginView.serialize_user(user)})

    @staticmethod
    def serialize_user(user):
        return {
            "id": user.pk,
            "username": user.username,
            "display_name": user.display_name,
            "is_platform_super_admin": user.is_platform_super_admin,
            "must_change_password": user.must_change_password,
        }


@method_decorator(csrf_protect, name="dispatch")
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        current_password = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        if not isinstance(current_password, str) or not isinstance(new_password, str):
            return Response({"detail": "Current and new passwords are required."}, status=400)
        if not current_password or not new_password:
            return Response({"detail": "Current and new passwords are required."}, status=400)

        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=request.user.pk)
            if not user.check_password(current_password):
                return Response({"detail": "Current password is incorrect."}, status=400)
            if current_password == new_password:
                return Response({"detail": "New password must be different."}, status=400)
            try:
                validate_password(new_password, user=user)
            except ValidationError as exc:
                return Response({"detail": list(exc.messages)}, status=400)

            user.set_password(new_password)
            user.must_change_password = False
            user.session_version += 1
            user.save(update_fields=["password", "must_change_password", "session_version"])
            record_event(
                event_code="auth.password.changed",
                actor=user,
                target_type="account",
                target_id=user.pk,
                request=request,
            )

        # Keep this session authenticated while invalidating every other session.
        update_session_auth_hash(request, user)
        request.session["accounts_session_version"] = user.session_version
        return Response({"user": LoginView.serialize_user(user), "detail": "Password changed."})


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        # Session deletion and its audit event share the same DB transaction.
        with transaction.atomic():
            logout(request)
            record_event(
                event_code="auth.logout",
                actor=user,
                target_type="account",
                target_id=user.pk,
                request=request,
            )
        return Response({"detail": "Logged out."})


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"user": LoginView.serialize_user(request.user)})
