"""Données structurées (schema.org, JSON-LD) lues par Google, Bing et les réseaux sociaux.

Elles décrivent SMART MOVE comme une entreprise identifiable (nom et variantes, logo,
ville, réseaux officiels), et donnent à certaines pages un affichage enrichi dans les
résultats : questions fréquentes, offres d'emploi, articles, fil d'Ariane.
Aucune information non publiée par l'équipe n'y est ajoutée.
"""
import json

from django.templatetags.static import static
from django.utils.html import strip_tags

from . import markup
from .i18n import LANGUAGES, path_for
from .models import localized
from .texts import get_text

ORG_ID = "#organisation"
SITE_ID = "#site"
EMPLOYMENT = {"cdi": "FULL_TIME", "cdd": "TEMPORARY", "internship": "INTERN", "freelance": "CONTRACTOR"}


def _abs(request, path):
    return request.build_absolute_uri(path)


def organization(request, lang, site):
    root = _abs(request, "/")
    org = {
        "@type": "Organization",
        "@id": root + ORG_ID,
        "name": "SMART MOVE",
        "alternateName": ["SmartMove", "Smart Move", "SM", "SMART MOVE Congo"],
        "url": root,
        "logo": _abs(request, static("img/logo-full.png")),
        "image": _abs(request, static("img/share/default-fr.png")),
        "slogan": "Mobility made smart",
        "description": get_text("meta.home.description", lang),
        "foundingLocation": {"@type": "Place", "name": "Kinshasa, République démocratique du Congo"},
        "areaServed": {"@type": "City", "name": "Kinshasa", "containedInPlace": {"@type": "Country", "name": "République démocratique du Congo"}},
        "address": {"@type": "PostalAddress", "addressLocality": "Kinshasa", "addressCountry": "CD"},
        "knowsLanguage": [info["html"] for info in LANGUAGES.values()],
    }
    if site.address:
        org["address"]["streetAddress"] = site.address
    same_as = [u for u in (site.facebook_url, site.instagram_url, site.linkedin_url, site.tiktok_url, site.web_app_url if site.app_open else "") if u]
    if same_as:
        org["sameAs"] = same_as
    contact = {"@type": "ContactPoint", "contactType": "customer service", "areaServed": "CD",
               "availableLanguage": ["French", "English", "Lingala"]}
    if site.contact_phone:
        contact["telephone"] = site.contact_phone
    if site.contact_email:
        contact["email"] = site.contact_email
    if len(contact) > 3:
        org["contactPoint"] = [contact]
    return org


def website(request, lang):
    root = _abs(request, "/")
    return {
        "@type": "WebSite",
        "@id": root + SITE_ID,
        "url": root,
        "name": "SMART MOVE",
        "alternateName": ["SmartMove", "smartmovecongo"],
        "inLanguage": LANGUAGES[lang]["html"],
        "publisher": {"@id": root + ORG_ID},
    }


def breadcrumb(request, lang, route, title=None, extra=()):
    items = [{"@type": "ListItem", "position": 1, "name": get_text("nav.home", lang), "item": _abs(request, path_for("home", lang))}]
    if route and route != "home":
        items.append({"@type": "ListItem", "position": 2, "name": get_text(f"meta.{route}.title", lang),
                      "item": _abs(request, path_for(route, lang))})
        if extra and title:
            items.append({"@type": "ListItem", "position": 3, "name": title, "item": _abs(request, path_for(route, lang, *extra))})
    return {"@type": "BreadcrumbList", "itemListElement": items}


def faq_page(lang, groups):
    questions = []
    for _cat, items in groups:
        for item in items:
            q, _ = localized(item, "question", lang)
            a, _ = localized(item, "answer", lang)
            questions.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(markup.render(a))}})
    return {"@type": "FAQPage", "mainEntity": questions} if questions else None


def article(request, lang, obj):
    title, _ = localized(obj, "title", lang)
    summary, _ = localized(obj, "summary", lang)
    data = {
        "@type": "NewsArticle",
        "headline": title[:110],
        "description": summary,
        "datePublished": obj.published_at.isoformat(),
        "dateModified": obj.updated_at.isoformat(),
        "inLanguage": LANGUAGES[lang]["html"],
        "author": {"@id": _abs(request, "/") + ORG_ID},
        "publisher": {"@id": _abs(request, "/") + ORG_ID},
        "mainEntityOfPage": _abs(request, path_for("news", lang, obj.slug)),
        "image": [_abs(request, obj.image.url) if obj.image else _abs(request, static("img/share/default-fr.png"))],
    }
    return data


def job_posting(request, lang, job):
    title, _ = localized(job, "title", lang)
    description, _ = localized(job, "description", lang)
    data = {
        "@type": "JobPosting",
        "title": title,
        "description": str(markup.render(description)),
        "datePosted": job.created_at.date().isoformat(),
        "employmentType": EMPLOYMENT.get(job.contract, "OTHER"),
        "hiringOrganization": {"@type": "Organization", "name": "SMART MOVE", "sameAs": _abs(request, "/"),
                               "logo": _abs(request, static("img/logo-full.png"))},
        "jobLocation": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": job.location or "Kinshasa", "addressCountry": "CD"}},
        "directApply": True,
        "url": _abs(request, path_for("careers", lang, job.slug)),
    }
    if job.closes_on:
        data["validThrough"] = job.closes_on.isoformat() + "T23:59:59"
    return data


def to_script(nodes):
    """Balise JSON-LD sûre : « < » est échappé pour qu'aucun contenu ne puisse fermer la balise."""
    graph = [n for n in nodes if n]
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">{payload}</script>'
