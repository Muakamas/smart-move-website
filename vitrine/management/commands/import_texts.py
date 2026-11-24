"""Importe un fichier CSV relu par des traducteurs (format de l'export de l'administration).

Colonnes attendues : key;note;fr;en;ln;en_review;ln_review (séparateur « ; »).
Seules les colonnes en / ln (et les indicateurs de relecture) sont mises à jour ;
le français de référence n'est modifié qu'avec --with-fr.
"""
import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from vitrine.models import Text
from vitrine.texts import clear_cache


class Command(BaseCommand):
    help = "Importe des traductions relues depuis un CSV."

    def add_arguments(self, parser):
        parser.add_argument("csv_path")
        parser.add_argument("--with-fr", action="store_true")

    @transaction.atomic
    def handle(self, csv_path, with_fr=False, **opts):
        with open(csv_path, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter=";"))
        if not rows or "key" not in rows[0]:
            raise CommandError("Fichier non reconnu : colonne « key » absente.")
        changed, unknown = 0, []
        for row in rows:
            try:
                obj = Text.objects.get(key=row["key"])
            except Text.DoesNotExist:
                unknown.append(row["key"])
                continue
            for lang in ("en", "ln") + (("fr",) if with_fr else ()):
                if lang in row and row[lang] is not None:
                    setattr(obj, lang, row[lang].strip())
            for flag in ("en_review", "ln_review"):
                if row.get(flag, "").strip() in ("0", "1"):
                    setattr(obj, flag, row[flag].strip() == "1")
            obj.save()
            changed += 1
        clear_cache()
        self.stdout.write(f"{changed} texte(s) mis à jour.")
        if unknown:
            self.stdout.write(self.style.WARNING(f"Clés inconnues ignorées : {', '.join(unknown[:20])}"))
