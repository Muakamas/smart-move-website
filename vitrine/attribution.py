"""Origine des visites : liens suivis (utm_*) et réseaux sociaux référents.

On ne garde qu'une information minimale (source, canal, campagne) dans un
cookie signé de premier niveau, valable 30 jours, sans identifiant personnel.
Elle est jointe à la demande si le visiteur envoie un formulaire. Le premier
contact compte : une nouvelle visite sans lien suivi ne remplace pas l'origine.
"""
import re
import unicodedata
from urllib.parse import urlparse

from django.core import signing

COOKIE = "sm_src"
MAX_AGE = 30 * 24 * 3600
SALT = "sm-attribution"
_CLEAN = re.compile(r"[^a-z0-9_.\-]")

# Domaine référent -> source normalisée (mêmes noms que dans les liens suivis).
SOCIAL_REFERRERS = {
    "facebook.com": "facebook", "fb.com": "facebook", "fb.me": "facebook", "messenger.com": "facebook",
    "instagram.com": "instagram",
    "linkedin.com": "linkedin", "lnkd.in": "linkedin",
    "tiktok.com": "tiktok",
    "whatsapp.com": "whatsapp", "wa.me": "whatsapp",
    "t.co": "x", "x.com": "x", "twitter.com": "x",
    "youtube.com": "youtube", "youtu.be": "youtube",
    "google.com": "google", "bing.com": "bing",
}


def _clean(value, size=60):
    """Minuscules, sans accents, espaces en tirets : « Chauffeurs Déc » -> « chauffeurs-dec »."""
    ascii_ = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode()
    return _CLEAN.sub("", ascii_.strip().lower().replace(" ", "-"))[:size]


def _from_referrer(request):
    host = (urlparse(request.META.get("HTTP_REFERER", "")).hostname or "").lower()
    if not host or host == request.get_host().split(":")[0]:
        return None
    for domain, source in SOCIAL_REFERRERS.items():
        if host == domain or host.endswith("." + domain):
            medium = "search" if source in ("google", "bing") else "social"
            return {"source": source, "medium": medium, "campaign": ""}
    return None


def detect(request):
    """Origine de la requête courante, ou None."""
    if request.GET.get("utm_source"):
        return {
            "source": _clean(request.GET.get("utm_source")),
            "medium": _clean(request.GET.get("utm_medium")),
            "campaign": _clean(request.GET.get("utm_campaign"), 80),
        }
    return _from_referrer(request)


def read(request):
    try:
        data = signing.loads(request.COOKIES.get(COOKIE, ""), salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:
        return {}
    return {k: str(data.get(k, ""))[:80] for k in ("source", "medium", "campaign")}


def remember(request, response):
    """À appeler sur les pages publiques : mémorise la première origine connue."""
    origin = detect(request)
    if origin and origin["source"] and not read(request):
        response.set_cookie(COOKIE, signing.dumps(origin, salt=SALT), max_age=MAX_AGE,
                            samesite="Lax", httponly=True, secure=request.is_secure())
