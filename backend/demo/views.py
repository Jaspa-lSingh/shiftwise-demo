from django.conf import settings
from django.contrib.auth import get_user_model
from django.http import Http404
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

DEMO_ACCOUNTS = {
    "admin": "admin@example.com",
    "employee": "maya.chen@example.com",
}


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def demo_login(request):
    """Issue tokens for a made-up demo account. Only exists when DEMO_MODE is on."""
    if not settings.DEMO_MODE:
        raise Http404
    email = DEMO_ACCOUNTS.get(request.data.get("role"))
    if not email:
        return Response({"detail": "role must be 'admin' or 'employee'"}, status=400)
    user = get_user_model().objects.filter(email=email).first()
    if not user:
        return Response({"detail": "Demo data has not been loaded"}, status=503)
    refresh = RefreshToken.for_user(user)
    return Response({"access": str(refresh.access_token), "refresh": str(refresh)})
