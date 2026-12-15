from django.conf import settings
from django.http import JsonResponse


def system_status(request):
    """Return non-sensitive public metadata used by the initial application shell."""
    return JsonResponse({
        "application": "TR Hub",
        "version": "3.0.0",
        "stage": "foundation",
        "default_language": settings.LANGUAGE_CODE,
        "supported_languages": [code for code, _name in settings.LANGUAGES],
        "timezone": settings.TIME_ZONE,
        "status": "operational",
    })
