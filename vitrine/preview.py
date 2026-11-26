"""Mode préproduction : site entier protégé par un mot de passe et non indexé.

Activé par SM_PREVIEW_PASSWORD. L'identifiant demandé par le navigateur est
« smartmove ». Désactiver (variable vide) au moment de l'ouverture au public.
"""
import base64
import hmac

from django.conf import settings
from django.http import HttpResponse

USERNAME = "smartmove"


class PreviewGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        password = getattr(settings, "PREVIEW_PASSWORD", "")
        if not password:
            return self.get_response(request)
        if request.path == "/robots.txt":
            response = HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")
        elif self._authorized(request, password):
            response = self.get_response(request)
        else:
            response = HttpResponse(
                "Site SMART MOVE en préproduction : accès réservé.", status=401,
                content_type="text/plain; charset=utf-8",
            )
            response["WWW-Authenticate"] = 'Basic realm="SMART MOVE - preproduction", charset="UTF-8"'
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response

    @staticmethod
    def _authorized(request, password):
        header = request.META.get("HTTP_AUTHORIZATION", "")
        if not header.startswith("Basic "):
            return False
        try:
            user, _, given = base64.b64decode(header[6:]).decode("utf-8").partition(":")
        except (ValueError, UnicodeDecodeError):
            return False
        return hmac.compare_digest(user, USERNAME) & hmac.compare_digest(given.encode(), password.encode())
