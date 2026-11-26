"""Double authentification de l'administration.

Après le mot de passe, chaque membre de l'équipe doit saisir un code à six
chiffres de son application d'authentification (Google Authenticator,
Microsoft Authenticator, Authy…). À la première connexion, il enregistre
l'application en scannant un QR code et reçoit 10 codes de secours à usage
unique. Activée par défaut hors développement (SM_REQUIRE_2FA).
"""
import secrets
from urllib.parse import quote

import segno
from django.conf import settings
from django.contrib import admin
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.safestring import mark_safe
from django_otp import login as otp_login
from django_otp import match_token
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice

APP_DEVICE = "Application d'authentification"
BACKUP_DEVICE = "Codes de secours"
BACKUP_COUNT = 10


def _admin(path=""):
    return f"/{settings.ADMIN_PATH}{path}"


class RequireTwoFactorMiddleware:
    """Toute page de l'administration exige une session vérifiée par un second facteur."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "REQUIRE_2FA", False) and request.path.startswith(_admin()):
            open_paths = (_admin("login/"), _admin("logout/"), _admin("double-authentification/"))
            user = getattr(request, "user", None)
            if (
                user is not None and user.is_authenticated and user.is_staff
                and not request.path.startswith(open_paths)
                and not user.is_verified()
            ):
                return redirect(f"{_admin('double-authentification/')}?next={quote(request.get_full_path())}")
        return self.get_response(request)


def _next_url(request):
    url = request.POST.get("next") or request.GET.get("next") or _admin()
    if url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return url
    return _admin()


def _new_backup_codes(user):
    """Remplace les codes de secours de l'utilisateur et retourne les nouveaux (affichés une seule fois)."""
    device, _ = StaticDevice.objects.get_or_create(user=user, name=BACKUP_DEVICE, defaults={"confirmed": True})
    device.token_set.all().delete()
    codes = [f"{secrets.randbelow(10**8):08d}" for _ in range(BACKUP_COUNT)]
    for code in codes:
        StaticToken.objects.create(device=device, token=code)
    return codes


@staff_member_required(login_url=f"/{settings.ADMIN_PATH}login/")
def two_factor_view(request):
    user = request.user
    context = {**admin.site.each_context(request), "title": "Code de vérification", "next": _next_url(request)}
    confirmed = TOTPDevice.objects.filter(user=user, confirmed=True).exists()

    if user.is_verified():
        return redirect(context["next"])

    if confirmed:
        # Vérification : code de l'application ou code de secours.
        if request.method == "POST":
            code = "".join(request.POST.get("code", "").split())
            device = match_token(user, code) if code.isdigit() else None
            if device is not None:
                otp_login(request, device)
                return redirect(context["next"])
            context["error"] = "Code incorrect ou expiré. Patientez quelques secondes, puis saisissez le code affiché maintenant dans l'application."
        return render(request, "admin/twofa_verify.html", context)

    # Enrôlement : première connexion de cet utilisateur.
    device = TOTPDevice.objects.filter(user=user, confirmed=False).first()
    if device is None:
        device = TOTPDevice.objects.create(user=user, name=APP_DEVICE, confirmed=False)
    if request.method == "POST":
        code = "".join(request.POST.get("code", "").split())
        if code.isdigit() and device.verify_token(code):
            with transaction.atomic():
                device.confirmed = True
                device.save()
                codes = _new_backup_codes(user)
            otp_login(request, device)
            context["codes"] = codes
            context["title"] = "Vos codes de secours"
            return render(request, "admin/twofa_codes.html", context)
        context["error"] = "Code incorrect. Vérifiez que l'heure du téléphone est réglée automatiquement, patientez quelques secondes, puis saisissez le nouveau code."
    context["title"] = "Activer la double authentification"
    qr = segno.make(device.config_url, error="m")
    context["qr_svg"] = mark_safe(qr.svg_inline(scale=5, dark="#333333", light="#FFFFFF"))
    secret = device.config_url.split("secret=")[1].split("&")[0]
    context["secret"] = " ".join(secret[i:i + 4] for i in range(0, len(secret), 4))
    return render(request, "admin/twofa_enroll.html", context)


@staff_member_required(login_url=f"/{settings.ADMIN_PATH}login/")
def backup_codes_view(request):
    """Régénère les codes de secours (session déjà vérifiée par le middleware)."""
    context = {**admin.site.each_context(request), "title": "Nouveaux codes de secours", "next": _admin()}
    if request.method == "POST":
        context["codes"] = _new_backup_codes(request.user)
        return render(request, "admin/twofa_codes.html", context)
    return render(request, "admin/twofa_regenerate.html", context)
