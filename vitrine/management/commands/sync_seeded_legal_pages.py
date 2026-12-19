"""Safely update only legal pages that still match the original seeded content.

Run without --apply first to preview. Manually edited or legally validated pages
are deliberately left untouched.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from vitrine.models import LegalPage

CONTENT = Path(__file__).resolve().parents[3] / "content"
BASELINE = Path(__file__).with_name("legal_seed_baseline.json")
FIELDS = ("title_fr", "title_en", "body_fr", "body_en")


class Command(BaseCommand):
    help = "Synchronise les pages légales de départ sans écraser les modifications manuelles."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Applique les changements après vérification du mode aperçu.",
        )

    @transaction.atomic
    def handle(self, *args, apply=False, **options):
        seed = json.loads((CONTENT / "seed.json").read_text(encoding="utf-8"))
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        updated = created = unchanged = skipped = 0

        for data in seed["legal"]:
            key = data["key"]
            if key not in baseline:
                continue
            page = LegalPage.objects.filter(key=key).first()
            values = {field: data.get(field, "") for field in FIELDS}

            if page is None:
                if apply:
                    LegalPage.objects.create(**data)
                created += 1
                self.stdout.write(f"{key}: {'création' if apply else 'serait créée'}")
                continue

            if all(getattr(page, field) == values[field] for field in FIELDS):
                unchanged += 1
                self.stdout.write(f"{key}: déjà à jour")
                continue

            if page.legal_validated:
                skipped += 1
                self.stdout.write(self.style.WARNING(f"{key}: ignorée (validation juridique déjà cochée)"))
                continue

            original = baseline[key]
            still_seeded = all(getattr(page, field) == original.get(field, "") for field in FIELDS)
            if not still_seeded:
                skipped += 1
                self.stdout.write(self.style.WARNING(f"{key}: ignorée (contenu modifié dans l'administration)"))
                continue

            if apply:
                for field, value in values.items():
                    setattr(page, field, value)
                page.save()
            updated += 1
            self.stdout.write(f"{key}: {'mise à jour effectuée' if apply else 'serait mise à jour'}")

        mode = "APPLIQUÉ" if apply else "APERÇU UNIQUEMENT"
        self.stdout.write(self.style.SUCCESS(
            f"{mode} — {created} création(s), {updated} mise(s) à jour, "
            f"{unchanged} déjà à jour, {skipped} ignorée(s)."
        ))
        if not apply and (created or updated):
            self.stdout.write("Relancez avec --apply pour appliquer les changements après contrôle.")
