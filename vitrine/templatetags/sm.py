"""Balises de gabarit du site (chargées automatiquement, voir settings.TEMPLATES)."""
from django import template
from django.templatetags.static import static
from django.utils.html import format_html

from .. import markup
from ..i18n import DEFAULT_LANG, path_for
from ..models import localized
from ..texts import get_text

register = template.Library()


def _lang(context):
    return context.get("lang") or DEFAULT_LANG


@register.simple_tag(takes_context=True)
def t(context, key):
    """Texte court traduit : {% t "home.hero.title" %}."""
    return get_text(key, _lang(context), context.get("request"))


@register.simple_tag(takes_context=True)
def tp(context, key):
    """Texte long traduit, mis en paragraphes : {% tp "about.story.body" %}."""
    return markup.render(get_text(key, _lang(context), context.get("request")))


@register.simple_tag(takes_context=True)
def url_for(context, route, *extra):
    """Adresse d'une page dans la langue courante : {% url_for "contact" %}."""
    return path_for(route, _lang(context), *extra)


@register.simple_tag(takes_context=True)
def field(context, obj, name):
    """Champ traduit d'un objet (actualité, FAQ…) avec repli sur le français."""
    value, fallback = localized(obj, name, _lang(context))
    request = context.get("request")
    if fallback and request is not None:
        request.sm_fallbacks = getattr(request, "sm_fallbacks", 0) + 1
    return value


@register.simple_tag(takes_context=True)
def field_md(context, obj, name):
    return markup.render(field(context, obj, name))


@register.filter
def md(value):
    return markup.render(value)


@register.simple_tag
def icon(name, cls=""):
    return format_html(
        '<svg class="icon {}" aria-hidden="true" focusable="false"><use href="{}#{}"></use></svg>',
        cls, static("img/icons.svg"), name,
    )


@register.simple_tag(takes_context=True)
def fallback_count(context):
    request = context.get("request")
    return getattr(request, "sm_fallbacks", 0) if request is not None else 0


@register.filter
def split(value, sep=" "):
    return value.split(sep)


@register.filter
def widget_type(bound_field):
    return bound_field.field.widget.__class__.__name__.lower()


@register.simple_tag(takes_context=True)
def structured_data(context):
    """Données structurées de la page (identité de SMART MOVE + éléments propres à la page)."""
    from django.utils.safestring import mark_safe

    from .. import seo

    request = context.get("request")
    if request is None:
        return ""
    lang, route = _lang(context), context.get("route", "")
    nodes = [seo.organization(request, lang, context["settings_site"]), seo.website(request, lang)]
    if route and route != "home":
        nodes.append(seo.breadcrumb(request, lang, route, getattr(request, "sm_title", None), getattr(request, "sm_extra", ())))
    nodes.extend(getattr(request, "sm_jsonld", []))
    return mark_safe(seo.to_script(nodes))
