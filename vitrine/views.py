from django.conf import settings
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET

from candidatures import services

from .i18n import LANGUAGES, ROUTES, best_lang_from_header, normalize_lang, path_for
from . import seo
from .models import Article, FAQItem, JobOffer, LegalPage, Zone, localized

# Pages qui portent un formulaire : route -> clé du formulaire.
FORM_PAGES = {
    "drivers": "driver",
    "owners": "owner",
    "business": "business",
    "contact": "contact",
    "app": "waitlist",
    "careers": "job",
}


def root(request):
    lang = request.COOKIES.get("sm_lang") or best_lang_from_header(request.META.get("HTTP_ACCEPT_LANGUAGE"))
    return HttpResponseRedirect(path_for("home", normalize_lang(lang)))


def _form_context(request, lang, route, **extra):
    """Traite le formulaire de la page ; Post/Redirect/Get après un envoi réussi."""
    key = FORM_PAGES.get(route)
    if not key:
        return {}, None
    form, sent = services.handle(request, lang, key, **extra)
    if sent:
        return {}, HttpResponseRedirect(request.path + "?envoye=1#formulaire")
    return {"form": form, "form_key": key, "sent": request.GET.get("envoye") == "1"}, None


def page(request, lang, route):
    context, redirect = _form_context(request, lang, route)
    if redirect:
        return redirect
    if route == "home":
        context["news"] = Article.objects.published()[:3]
    elif route == "help":
        items = FAQItem.objects.published()
        groups = {}
        for item in items:
            groups.setdefault(item.category, []).append(item)
        context["faq_groups"] = [(c, groups[c]) for c, _ in FAQItem.CATEGORY if c in groups]
        request.sm_jsonld = [seo.faq_page(lang, context["faq_groups"])]
    elif route == "coverage":
        context["zones"] = Zone.objects.published().filter(parent__isnull=True).prefetch_related("areas")
    elif route == "news":
        context["articles"] = Article.objects.published()
    elif route == "careers":
        context["jobs"] = [j for j in JobOffer.objects.published() if j.is_open]
    elif route == "legal":
        context["legal_pages"] = LegalPage.objects.all()
    return render(request, f"pages/{route}.html", context)


def article(request, lang, route, slug):
    obj = get_object_or_404(Article.objects.published(), slug=slug)
    request.sm_extra = (slug,)
    request.sm_title = localized(obj, "title", lang)[0]
    request.sm_jsonld = [seo.article(request, lang, obj)]
    others = Article.objects.published().exclude(pk=obj.pk)[:3]
    return render(request, "pages/article.html", {"article": obj, "others": others})


def job(request, lang, route, slug):
    obj = get_object_or_404(JobOffer.objects.published(), slug=slug)
    if not obj.is_open:
        raise Http404
    request.sm_extra = (slug,)
    request.sm_title = localized(obj, "title", lang)[0]
    request.sm_jsonld = [seo.job_posting(request, lang, obj)]
    context, redirect = _form_context(request, lang, route, job=obj)
    if redirect:
        return redirect
    context["job"] = obj
    return render(request, "pages/job.html", context)


def legal(request, lang, route, key):
    obj = get_object_or_404(LegalPage, key=key)
    request.sm_extra = (key,)
    request.sm_title = localized(obj, "title", lang)[0]
    return render(request, "pages/legal_page.html", {"legal": obj})


@require_GET
def robots(request):
    lines = ["User-agent: *", f"Disallow: /{settings.ADMIN_PATH}", "Disallow: /*?envoye=",
             f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_GET
def security_txt(request):
    """RFC 9116 : où signaler une faille de sécurité."""
    from datetime import timedelta

    from django.utils import timezone

    from .models import SiteSettings

    contact = settings.SECURITY_CONTACT or SiteSettings.load().contact_email
    contact = f"mailto:{contact}" if contact and "@" in contact and not contact.startswith("mailto:") else contact
    contact = contact or request.build_absolute_uri(path_for("contact", "fr"))
    expires = (timezone.now() + timedelta(days=365)).strftime("%Y-%m-%dT00:00:00Z")
    lines = [f"Contact: {contact}", f"Expires: {expires}", "Preferred-Languages: fr, en",
             f"Canonical: {request.build_absolute_uri('/.well-known/security.txt')}",
             f"Policy: {request.build_absolute_uri(path_for('legal', 'fr', 'terms'))}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


@require_GET
def sitemap(request):
    entries = []

    def add(route, *extra, lastmod=None):
        alternates = {code: request.build_absolute_uri(path_for(route, code, *extra)) for code in LANGUAGES}
        for code in LANGUAGES:
            entries.append({"loc": alternates[code], "alternates": alternates, "lastmod": lastmod})

    for route in ROUTES:
        add(route)
    for a in Article.objects.published():
        add("news", a.slug, lastmod=a.updated_at)
    for j in JobOffer.objects.published():
        if j.is_open:
            add("careers", j.slug)
    for lp in LegalPage.objects.all():
        add("legal", lp.key, lastmod=lp.updated_at)
    xml = render_to_string("sitemap.xml", {"entries": entries})
    return HttpResponse(xml, content_type="application/xml")


def not_found(request, exception=None):
    lang = normalize_lang(request.path.strip("/").split("/")[0])
    request.lang = lang
    return render(request, "404.html", {"lang": lang}, status=404)


def server_error(request):
    return HttpResponse(
        "<!doctype html><meta charset=utf-8><title>SMART MOVE</title>"
        "<p style='font-family:sans-serif'>Une erreur est survenue. Merci de réessayer dans un instant. "
        "/ Something went wrong. Please try again shortly.</p>",
        status=500,
    )
