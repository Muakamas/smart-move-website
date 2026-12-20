"""Met à jour prudemment les questions de la FAQ de départ déjà installées.

Une question n'est mise à jour que si son contenu est encore EXACTEMENT celui livré
à l'origine (faq_seed_baseline.json) : toute question retouchée dans l'administration
est laissée telle quelle. Les questions supprimées par l'équipe ne sont pas recréées.
Lancer d'abord sans --apply pour voir l'aperçu.
"""
import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from vitrine.models import FAQItem

CONTENT = Path(__file__).resolve().parents[3] / "content"
BASELINE = Path(__file__).with_name("faq_seed_baseline.json")
FIELDS = tuple(f"{part}_{lang}" for part in ("question", "answer") for lang in ("fr", "en", "ln"))


class Command(BaseCommand):
    help = "Synchronise les questions de la FAQ de départ sans écraser les modifications de l'équipe."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Applique les changements après l'aperçu.")

    @transaction.atomic
    def handle(self, *args, apply=False, **options):
        seed = json.loads((CONTENT / "seed.json").read_text(encoding="utf-8"))["faq"]
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        updated = unchanged = skipped = 0
        for data in seed:
            original = baseline.get(data["question_fr"])
            if original is None:
                continue   # question nouvelle : load_site_content s'en charge
            item = FAQItem.objects.filter(question_fr=data["question_fr"]).first()
            if item is None and data["question_fr"] == "Comment suivre ma course ?":
                item = FAQItem.objects.filter(question_fr="Puis-je partager ma course avec un proche ?").first()
            if item is None:
                continue   # supprimée par l'équipe : on la laisse supprimée
            target = {f: data.get(f, "") for f in FIELDS}
            if all(getattr(item, f) == target[f] for f in FIELDS):
                if apply and not item.is_published:
                    item.is_published = True
                    item.save(update_fields=["is_published"])
                    updated += 1
                else:
                    unchanged += 1
                continue
            if not all(getattr(item, f) == original.get(f, "") for f in FIELDS):
                skipped += 1
                self.stdout.write(self.style.WARNING(f"« {data['question_fr']} » : ignorée (modifiée dans l'administration)"))
                continue
            if apply:
                for f, v in target.items():
                    setattr(item, f, v)
                item.is_published = True
                item.save()
            updated += 1
        mode = "APPLIQUÉ" if apply else "APERÇU UNIQUEMENT"
        self.stdout.write(self.style.SUCCESS(f"{mode} — {updated} question(s) mise(s) à jour, {unchanged} déjà à jour, {skipped} ignorée(s)."))
        if not apply and updated:
            self.stdout.write("Relancez avec --apply pour appliquer.")
