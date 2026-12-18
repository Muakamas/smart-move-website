"""Charge le contenu de départ (textes, FAQ, zones, pages légales).

Par défaut, n'écrase JAMAIS ce que l'équipe a modifié dans l'administration :
- textes absents : créés ;
- textes de départ mis à jour dans le dépôt : appliqués seulement si l'équipe n'y a pas touché ;
- FAQ, zones et pages légales : créées seulement si leur table est vide.
--overwrite remplace tous les textes par ceux du dépôt.
"""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from vitrine.models import FAQItem, LegalPage, SeedLog, SiteSettings, Text, Zone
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
        created = updated = kept = 0
        for key, v in texts.items():
            obj = existing.get(key)
            if obj is None:
                obj = Text(key=key, fr=v["fr"], en=v.get("en", ""), ln=v.get("ln", ""), note=v.get("note", ""))
                obj.seed_hash = obj.content_hash()
                obj.save()
                created += 1
                continue
            seed = Text(fr=v["fr"], en=v.get("en", ""), ln=v.get("ln", ""))
            if obj.content_hash() == seed.content_hash():
                if obj.seed_hash != obj.content_hash():
                    Text.objects.filter(pk=obj.pk).update(seed_hash=obj.content_hash())
                continue
            # Le texte de départ a changé. On ne l'applique que si l'équipe n'a pas retouché ce texte
            # (ou si --overwrite est demandé).
            untouched = bool(obj.seed_hash) and obj.seed_hash == obj.content_hash()
            if overwrite or untouched:
                obj.fr, obj.en, obj.ln, obj.note = seed.fr, seed.en, seed.ln, v.get("note", "")
                obj.en_review = obj.ln_review = True
                obj.seed_hash = seed.content_hash()
                obj.save()
                updated += 1
            else:
                kept += 1
        clear_cache()
        self.stdout.write(f"Textes : {created} créé(s), {updated} mis à jour, {kept} gardé(s) car modifiés par l'équipe "
                          f"({len(texts)} dans le fichier).")

        seed = json.loads((CONTENT / "seed.json").read_text(encoding="utf-8"))
        delivered = set(SeedLog.objects.filter(kind="faq").values_list("key", flat=True))
        present = set(FAQItem.objects.values_list("question_fr", flat=True))
        added = []
        for item in seed["faq"]:
            key = item["question_fr"]
            if key in delivered:
                continue   # déjà livrée une fois : si l'équipe l'a supprimée, on la laisse supprimée
            if key not in present:
                added.append(FAQItem.objects.create(**item))
            SeedLog.objects.create(kind="faq", key=key)
        if added:
            self.stdout.write(f"FAQ : {len(added)} nouvelle(s) question(s) ajoutée(s).")
        if not LegalPage.objects.exists():
            for page in seed["legal"]:
                LegalPage.objects.create(**page)
            self.stdout.write(f"Pages légales : {len(seed['legal'])} créée(s) (provisoires).")
        if not Zone.objects.exists():
            for zone in seed["zones"]:
                Zone.objects.create(**zone)
            self.stdout.write(f"Zones : {len(seed['zones'])} créée(s).")
        SiteSettings.load()
