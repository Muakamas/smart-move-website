from django.conf import settings
from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver
from django.http import HttpResponse

from . import attribution, security
from .i18n import LANGUAGES

PUBLIC_CSP = (
    "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
    "font-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; "
    "base-uri 'self'; object-src 'none'"
)
ADMIN_CSP = (
    "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
    "font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.admin_prefix = "/" + settings.ADMIN_PATH

    def __call__(self, request):
        response = self.get_response(request)
        is_admin = request.path.startswith(self.admin_prefix)
        response.headers.setdefault("Content-Security-Policy", ADMIN_CSP if is_admin else PUBLIC_CSP)
        response.headers.setdefault("Permissions-Policy", "geolocation=(), camera=(), microphone=(), payment=()")
        if is_admin:
            response.headers["Cache-Control"] = "no-store"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response


class SiteLanguageMiddleware:
    """Fixe request.lang à partir de l'adresse (/fr/, /en/, /ln/) et retient le choix."""

    COOKIE = "sm_lang"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.lang = None
        response = self.get_response(request)
        lang = getattr(request, "lang", None)
        if lang and response.status_code == 200:
            attribution.remember(request, response)
        if lang and request.COOKIES.get(self.COOKIE) != lang:
            response.set_cookie(self.COOKIE, lang, max_age=365 * 24 * 3600, samesite="Lax",
                                secure=not settings.DEBUG, httponly=True)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        lang = view_kwargs.get("lang")
        if lang in LANGUAGES:
            request.lang = lang
            request.route = view_kwargs.get("route", "")
            from django.utils import translation

            translation.activate("en" if lang == "en" else "fr")


class AdminLoginThrottleMiddleware:
    """Bloque temporairement une adresse après trop d'échecs de connexion à l'administration."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.login_path = f"/{settings.ADMIN_PATH}login/"

    def __call__(self, request):
        if request.method == "POST" and request.path == self.login_path:
            if security.count("admin-login", request) >= settings.ADMIN_LOGIN_MAX_ATTEMPTS:
                return HttpResponse(
                    "Trop de tentatives de connexion. Réessayez dans 15 minutes.", status=429,
                    content_type="text/plain; charset=utf-8",
                )
        return self.get_response(request)


@receiver(user_login_failed)
def _count_failed_login(sender, credentials, request=None, **kwargs):
    if request is not None:
        security.hit("admin-login", request, settings.ADMIN_LOGIN_MAX_ATTEMPTS, settings.ADMIN_LOGIN_WINDOW_SECONDS)
