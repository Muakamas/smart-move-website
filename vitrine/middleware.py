from django.conf import settings
from django.contrib.auth.signals import user_login_failed
from django.dispatch import receiver
from django.http import HttpResponse, HttpResponsePermanentRedirect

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


class CanonicalHostMiddleware:
    """Redirige www.<domaine> (et toute autre adresse autorisée) vers l'adresse officielle."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        canonical = settings.CANONICAL_HOST
        if canonical:
            host = request.get_host().split(":")[0].lower()   # valide l'en-tête Host au passage
            if host != canonical:
                return HttpResponsePermanentRedirect(f"https://{canonical}{request.get_full_path()}")
        return self.get_response(request)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.admin_prefix = "/" + settings.ADMIN_PATH

    def __call__(self, request):
        response = self.get_response(request)
        is_admin = request.path.startswith(self.admin_prefix)
        response.headers.setdefault("Content-Security-Policy", ADMIN_CSP if is_admin else PUBLIC_CSP)
        response.headers.setdefault("Permissions-Policy", "geolocation=(), camera=(), microphone=(), payment=(), usb=(), interest-cohort=()")
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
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


class AdminIPAllowlistMiddleware:
    """Si SM_ADMIN_ALLOWED_IPS est défini, l'administration n'existe pas (404) pour les autres adresses."""

    def __init__(self, get_response):
        import ipaddress

        self.get_response = get_response
        self.prefix = "/" + settings.ADMIN_PATH
        self.networks = [ipaddress.ip_network(n, strict=False) for n in settings.ADMIN_ALLOWED_IPS]

    def __call__(self, request):
        if self.networks and request.path.startswith(self.prefix):
            import ipaddress

            from django.http import Http404

            try:
                ip = ipaddress.ip_address(security.client_ip(request))
            except ValueError:
                raise Http404
            if not any(ip in n for n in self.networks):
                raise Http404
        return self.get_response(request)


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
