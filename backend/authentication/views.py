import jwt
from django.conf import settings
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta

from .serializers import UserSerializer, RegisterSerializer, LoginSerializer

User = get_user_model()


def count_attempt(key):
    """Add one to a rate-limit counter that resets 15 minutes after the first attempt."""
    cache.add(key, 0, timeout=900)
    cache.incr(key)


# -------------------------
# Admin-Only Login
# -------------------------
class AdminLoginView(generics.GenericAPIView):
    """
    Admin Login Endpoint with OTP Verification.
    Expects: email, password, id_code.
    Enforces: user.is_staff == True AND OTP is verified.
    """
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        data = request.data
        email = data.get("email")

        # Rate limiting check
        login_attempts = cache.get(f"admin_login_attempts_{email}", 0)
        if login_attempts >= 5:
            return Response(
                {"detail": "Too many login attempts. Please try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # OTP verification check
        is_verified = cache.get(f"verified_admin_{email}")
        if not is_verified:
            count_attempt(f"admin_login_attempts_{email}")
            return Response(
                {"detail": "OTP verification required before login"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(data=data)
        try:
            serializer.is_valid(raise_exception=True)
            user = serializer.validated_data.get('user')

            if not user.is_staff:
                count_attempt(f"admin_login_attempts_{email}")
                return Response(
                    {"detail": "Not an admin user."},
                    status=status.HTTP_403_FORBIDDEN
                )

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)

            # Clean up cache
            cache.delete(f"verified_admin_{email}")
            cache.delete(f"admin_otp_{email}")
            cache.delete(f"admin_login_attempts_{email}")

            # Update last login
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])

            return Response({
                "refresh": str(refresh),
                "access": access_token,
            }, status=status.HTTP_200_OK)

        except ValidationError as e:
            count_attempt(f"admin_login_attempts_{email}")
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# -------------------------
# Employee (or General) Login
# -------------------------
class EmployeeLoginView(generics.GenericAPIView):
    """
    Employee Login Endpoint with OTP Verification.
    Expects: email, password, id_code.
    Enforces: OTP verification before login.
    """
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        email = request.data.get("email")

        # Rate limiting check
        login_attempts = cache.get(f"employee_login_attempts_{email}", 0)
        if login_attempts >= 5:
            return Response(
                {"detail": "Too many login attempts. Please try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # OTP verification check
        is_verified = cache.get(f"verified_employee_{email}")
        if not is_verified:
            count_attempt(f"employee_login_attempts_{email}")
            return Response(
                {"detail": "OTP verification required before login"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            user = serializer.validated_data.get('user')

            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)

            # Clean up cache
            cache.delete(f"verified_employee_{email}")
            cache.delete(f"employee_otp_{email}")
            cache.delete(f"employee_login_attempts_{email}")

            # Update last login
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])

            return Response({
                "refresh": str(refresh),
                "access": access_token,
            }, status=status.HTTP_200_OK)

        except ValidationError as e:
            count_attempt(f"employee_login_attempts_{email}")
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

# -------------------------
# Registration
# -------------------------
class RegisterView(APIView):
    """
    Registration Endpoint:
    Creates a new user, returns JWT tokens.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        # Rate limiting for registration
        ip_address = request.META.get('REMOTE_ADDR')
        registration_attempts = cache.get(f"registration_attempts_{ip_address}", 0)
        if registration_attempts >= 3:
            return Response(
                {"detail": "Too many registration attempts. Please try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        serializer = RegisterSerializer(data=request.data)
        try:
            if serializer.is_valid():
                user = serializer.save()
                refresh = RefreshToken.for_user(user)
                access_token = str(refresh.access_token)

                # Clean up rate limiting
                cache.delete(f"registration_attempts_{ip_address}")

                return Response({
                    "message": "User registered successfully",
                    "access": access_token,
                    "refresh": str(refresh),
                }, status=status.HTTP_201_CREATED)

            count_attempt(f"registration_attempts_{ip_address}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except ValidationError as e:
            count_attempt(f"registration_attempts_{ip_address}")
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
