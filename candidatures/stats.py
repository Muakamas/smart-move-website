"""Page « Origine des demandes » de l'administration et générateur de liens suivis.

Répond à une seule question : quels canaux (réseaux sociaux, bouche-à-oreille,
terrain…) apportent réellement des demandes, et lesquelles sont retenues ?
"""
from datetime import timedelta
from urllib.parse import urlencode

from django import forms
from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from vitrine.attribution import _clean
from vitrine.i18n import LANGUAGES, ROUTES, path_for

from .models import HEARD_FROM, SUBMISSION_MODELS

PERIODS = {"30": 30, "90": 90, "365": 365, "all": None}
SOURCES = ["facebook", "whatsapp", "tiktok", "instagram", "linkedin", "x", "youtube", "google", "affiche", "partenaire"]
MEDIUMS = [("social", "Publication (organique)"), ("paid", "Publicité payante"), ("message", "Message direct / chaîne"),
           ("print", "Imprimé / QR code"), ("email", "E-mail")]


class LinkForm(forms.Form):
    page = forms.ChoiceField(label="Page de destination", choices=[(r, r) for r in ROUTES])
    lang = forms.ChoiceField(label="Langue", choices=[(c, i["name"]) for c, i in LANGUAGES.items()])
    source = forms.ChoiceField(label="Réseau / source", choices=[(s, s) for s in SOURCES])
    medium = forms.ChoiceField(label="Type de diffusion", choices=MEDIUMS)
    campaign = forms.CharField(label="Campagne", max_length=60, required=False,
                               help_text="Ex. recrutement-chauffeurs-2026-12 (minuscules, tirets).")

    def __init__(self, *args, **kwargs):
        from vitrine.texts import get_text

        super().__init__(*args, **kwargs)
        self.fields["page"].choices = [(r, get_text(f"meta.{r}.title", "fr")) for r in ROUTES]


def origin_view(request):
    if not any(request.user.has_perm(f"candidatures.view_{m._meta.model_name}") for m in SUBMISSION_MODELS):
        raise PermissionDenied
    period = request.GET.get("periode", "90")
    days = PERIODS.get(period, 90)
    since = timezone.now() - timedelta(days=days) if days else None

    models = [m for m in SUBMISSION_MODELS if request.user.has_perm(f"candidatures.view_{m._meta.model_name}")]
    accepted = Count("id", filter=Q(status="accepted"))
    measured, declared, totals = {}, {}, []
    heard_labels = dict(HEARD_FROM)
    for model in models:
        qs = model.objects.all()
        if since:
            qs = qs.filter(created_at__gte=since)
        name = str(model._meta.verbose_name_plural).capitalize()
        totals.append((name, qs.count()))
        for row in qs.values("source", "campaign").annotate(n=Count("id"), ok=accepted):
            key = (row["source"] or "(direct / inconnu)", row["campaign"] or "—")
            cell = measured.setdefault(key, {"total": 0, "ok": 0, "by": {}})
            cell["total"] += row["n"]
            cell["ok"] += row["ok"]
            cell["by"][name] = cell["by"].get(name, 0) + row["n"]
        for row in qs.values("heard_from").annotate(n=Count("id"), ok=accepted):
            label = heard_labels.get(row["heard_from"], "(non renseigné)")
            cell = declared.setdefault(label, {"total": 0, "ok": 0})
            cell["total"] += row["n"]
            cell["ok"] += row["ok"]

    link = None
    form = LinkForm(request.GET if "page" in request.GET else None)
    if form.is_valid():
        d = form.cleaned_data
        params = {"utm_source": d["source"], "utm_medium": d["medium"]}
        if d["campaign"]:
            params["utm_campaign"] = _clean(d["campaign"], 80)
        link = request.build_absolute_uri(path_for(d["page"], d["lang"])) + "?" + urlencode(params)

    context = {
        **admin.site.each_context(request),
        "title": "Origine des demandes",
        "period": period,
        "periods": [("30", "30 jours"), ("90", "90 jours"), ("365", "12 mois"), ("all", "Tout")],
        "totals": totals,
        "measured": sorted(measured.items(), key=lambda kv: -kv[1]["total"]),
        "declared": sorted(declared.items(), key=lambda kv: -kv[1]["total"]),
        "form": form,
        "link": link,
    }
    return render(request, "admin/origine.html", context)
