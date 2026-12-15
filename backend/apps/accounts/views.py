from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView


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

        login(request, user)
        return Response({"user": self.serialize_user(user)})

    @staticmethod
    def serialize_user(user):
        return {
            "id": user.pk,
            "username": user.username,
            "display_name": user.display_name,
            "is_platform_super_admin": user.is_platform_super_admin,
        }


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"detail": "Logged out."})


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"user": LoginView.serialize_user(request.user)})
