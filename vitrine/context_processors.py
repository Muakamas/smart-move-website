from django.conf import settings

from .i18n import DEFAULT_LANG, LANGUAGES, ROUTES, path_for
from .models import SiteSettings
from .share import theme_for


def site(request):
    lang = getattr(request, "lang", None) or DEFAULT_LANG
    route = getattr(request, "route", "") or ""
    extra = getattr(request, "sm_extra", ())
    alternates = []
    if route in ROUTES:
        for code, info in LANGUAGES.items():
            alternates.append({"code": code, "info": info, "path": path_for(route, code, *extra)})
    return {
        "lang": lang,
        "lang_info": LANGUAGES[lang],
        "languages": LANGUAGES,
        "route": route,
        "alternates": alternates,
        "settings_site": SiteSettings.load(),
        "debug": settings.DEBUG,
        "share_image": f"img/share/{theme_for(route)}-{lang}.png",
    }
