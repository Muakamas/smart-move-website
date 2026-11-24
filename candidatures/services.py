"""Traitement commun d'un formulaire public (anti-abus, enregistrement, avis interne)."""
import logging

from django.conf import settings
from django.core.mail import send_mail

from vitrine import attribution, security
from vitrine.models import SiteSettings
from vitrine.texts import get_text

from .forms import FORMS

log = logging.getLogger("smartmove")


def handle(request, lang, key, **extra):
    """Retourne (formulaire, envoyé?)."""
    form_class, model = FORMS[key]
    if request.method != "POST" or request.POST.get("form") != key:
        return form_class(lang=lang), False

    form = form_class(request.POST, request.FILES, lang=lang)
    if form.is_spam():
        # Réponse identique à un succès : le robot n'apprend rien. Rien n'est enregistré.
        log.info("Envoi rejeté (anti-abus) sur le formulaire %s", key)
        return form_class(lang=lang), True
    if not security.hit(f"form:{key}", request, settings.FORM_RATE_PER_HOUR, 3600):
        form.add_error(None, get_text("form.error.rate", lang))
        return form, False
    if not form.is_valid():
        return form, False

    # Origine : cookie du premier contact, sinon la requête elle-même (lien suivi ou référent).
    origin = attribution.read(request) or attribution.detect(request) or {}
    obj = form.save(model, request, security.ip_hash(request), origin=origin, **extra)
    notify(obj)
    return form_class(lang=lang), True


def notify(obj):
    """Avis interne sans donnée personnelle détaillée ni pièce jointe."""
    recipients = [e.strip() for e in SiteSettings.load().notify_emails.split(",") if e.strip()]
    if not recipients:
        return
    subject = f"[Site SMART MOVE] Nouvelle demande : {obj._meta.verbose_name}"
    body = (
        f"Une nouvelle demande « {obj._meta.verbose_name} » a été reçue sur le site.\n"
        f"Consultez-la dans l'administration : /{settings.ADMIN_PATH}{obj._meta.app_label}/{obj._meta.model_name}/{obj.pk}/change/\n"
    )
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, recipients, fail_silently=False)
    except Exception:  # l'envoi d'un avis ne doit jamais faire perdre la demande
        log.exception("Échec de l'envoi de l'avis interne")
