from django.conf import settings
from django.http import JsonResponse

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
ALLOWED_PATHS = {"/api/demo/login/", "/api/token/refresh/"}


class DemoReadOnlyMiddleware:
    """In demo mode, reject every request that could change data or send email."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            settings.DEMO_MODE
            and request.method not in SAFE_METHODS
            and request.path not in ALLOWED_PATHS
        ):
            message = "This is a read-only demo, so changes aren't saved."
            return JsonResponse({"detail": message, "error": message, "demo": True}, status=403)
        return self.get_response(request)
