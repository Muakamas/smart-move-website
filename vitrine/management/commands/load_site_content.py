"""Charge le contenu de départ (textes, FAQ, zones, pages légales).

Par défaut, n'écrase JAMAIS ce que l'équipe a modifié dans l'administration :
seuls les textes absents sont créés, et la FAQ, les zones et les pages légales
ne sont créées que si leur table est vide. --overwrite remplace les textes.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from vitrine.models import FAQItem, LegalPage, SiteSettings, Text, Zone
from vitrine.texts import clear_cache

CONTENT = Path(settings.BASE_DIR) / "content"


class Command(BaseCommand):
    help = "Charge le contenu de départ du site sans écraser les modifications de l'équipe."

    def add_arguments(self, parser):
        parser.add_argument("--overwrite", action="store_true", help="Remplace aussi les textes existants.")

    @transaction.atomic
    def handle(self, *args, overwrite=False, **opts):
        texts = json.loads((CONTENT / "texts.json").read_text(encoding="utf-8"))
        existing = {t.key: t for t in Text.objects.all()}
        created = updated = 0
        for key, v in texts.items():
            obj = existing.get(key)
            if obj is None:
                Text.objects.create(key=key, fr=v["fr"], en=v.get("en", ""), ln=v.get("ln", ""), note=v.get("note", ""))
                created += 1
            elif overwrite:
                obj.fr, obj.en, obj.ln, obj.note = v["fr"], v.get("en", ""), v.get("ln", ""), v.get("note", "")
                obj.save()
                updated += 1
        clear_cache()
        self.stdout.write(f"Textes : {created} créé(s), {updated} remplacé(s), {len(texts)} dans le fichier.")

        seed = json.loads((CONTENT / "seed.json").read_text(encoding="utf-8"))
        if not FAQItem.objects.exists():
            for item in seed["faq"]:
                FAQItem.objects.create(**item)
            self.stdout.write(f"FAQ : {len(seed['faq'])} question(s) créée(s).")
        if not LegalPage.objects.exists():
            for page in seed["legal"]:
                LegalPage.objects.create(**page)
            self.stdout.write(f"Pages légales : {len(seed['legal'])} créée(s) (provisoires).")
        if not Zone.objects.exists():
            for zone in seed["zones"]:
                Zone.objects.create(**zone)
            self.stdout.write(f"Zones : {len(seed['zones'])} créée(s).")
        SiteSettings.load()
