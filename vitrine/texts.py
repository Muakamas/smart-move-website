"""Lecture des textes du site avec cache et repli sur le français."""
import logging

from django.core.cache import cache

from .i18n import DEFAULT_LANG, LANG_CODES

log = logging.getLogger("smartmove")
CACHE_KEY = "sm:texts:v1:{lang}"


def _load(lang):
    from .models import Text

    data = cache.get(CACHE_KEY.format(lang=lang))
    if data is None:
        data = {}
        for key, fr, translated in Text.objects.values_list("key", "fr", lang if lang != DEFAULT_LANG else "fr"):
            data[key] = (translated, False) if (translated or "").strip() else (fr, lang != DEFAULT_LANG)
        cache.set(CACHE_KEY.format(lang=lang), data, None)
    return data


def clear_cache():
    for lang in LANG_CODES:
        cache.delete(CACHE_KEY.format(lang=lang))


def get_text(key, lang, request=None):
    """Retourne le texte de la clé dans la langue ; note les replis sur la requête."""
    value = _load(lang).get(key)
    if value is None:
        log.warning("Texte manquant : %s", key)
        return f"[{key}]"
    text, fallback = value
    if fallback and request is not None:
        request.sm_fallbacks = getattr(request, "sm_fallbacks", 0) + 1
    return text
