"""Outils anti-abus communs : empreinte d'adresse IP et limitation de débit."""
import hashlib
import os

from django.conf import settings
from django.core.cache import cache

BEHIND_PROXY = os.environ.get("SM_BEHIND_PROXY", "0") == "1"


def client_ip(request):
    if BEHIND_PROXY:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            # Dernière adresse = celle ajoutée par notre propre serveur frontal.
            return forwarded.split(",")[-1].strip()
    return request.META.get("REMOTE_ADDR", "")


def ip_hash(request):
    """Empreinte non réversible : on ne conserve jamais l'adresse IP en clair."""
    raw = f"{settings.IP_SALT}:{client_ip(request)}".encode()
    return hashlib.sha256(raw).hexdigest()[:32]


def hit(bucket, request, limit, window):
    """Compte une action ; retourne False si la limite est dépassée."""
    key = f"sm:rl:{bucket}:{ip_hash(request)}"
    cache.add(key, 0, window)
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        count = 1
    return count <= limit


def count(bucket, request):
    return cache.get(f"sm:rl:{bucket}:{ip_hash(request)}", 0)
