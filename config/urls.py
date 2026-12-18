from django.conf import settings
from django.contrib import admin
from django.urls import path, re_path
from django.views.static import serve

from candidatures.stats import origin_view
from candidatures.views import download_document
from vitrine import twofa, views
from vitrine.i18n import LANGUAGES, ROUTES

handler404 = "vitrine.views.not_found"
handler500 = "vitrine.views.server_error"

DETAIL_VIEWS = {"news": views.article, "careers": views.job, "legal": views.legal}
DETAIL_PARAM = {"news": "slug", "careers": "slug", "legal": "key"}

urlpatterns = [
    path("", views.root, name="root"),
    path("robots.txt", views.robots),
    path("sitemap.xml", views.sitemap),
    path(".well-known/security.txt", views.security_txt),
    path(f"{settings.ADMIN_PATH}documents/<int:pk>/", download_document, name="private-document"),
    path(f"{settings.ADMIN_PATH}double-authentification/", twofa.two_factor_view, name="admin-2fa"),
    path(f"{settings.ADMIN_PATH}codes-de-secours/", twofa.backup_codes_view, name="admin-backup-codes"),
    path(f"{settings.ADMIN_PATH}origine-des-demandes/", admin.site.admin_view(origin_view), name="admin-origin"),
    path(settings.ADMIN_PATH, admin.site.urls),
]

# Une adresse explicite par page et par langue : lisible, sans magie, facile à tester.
for lang in LANGUAGES:
    for route, slugs in ROUTES.items():
        prefix = f"{lang}/{slugs[lang]}/" if slugs[lang] else f"{lang}/"
        kwargs = {"lang": lang, "route": route}
        urlpatterns.append(path(prefix, views.page, kwargs, name=f"{route}-{lang}"))
        if route in DETAIL_VIEWS:
            param = DETAIL_PARAM[route]
            urlpatterns.append(path(f"{prefix}<slug:{param}>/", DETAIL_VIEWS[route], kwargs, name=f"{route}-detail-{lang}"))

if settings.DEBUG:
    urlpatterns.append(re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}))
