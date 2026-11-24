"""Rapport de couverture des traductions."""
from django.core.management.base import BaseCommand

from vitrine.models import Text


class Command(BaseCommand):
    help = "Affiche l'état des traductions (présentes, à relire) par langue."

    def handle(self, *args, **opts):
        total = Text.objects.count()
        for lang in ("en", "ln"):
            present = Text.objects.exclude(**{lang: ""}).count()
            review = Text.objects.exclude(**{lang: ""}).filter(**{f"{lang}_review": True}).count()
            pct = 100 * present / total if total else 0
            self.stdout.write(f"{lang.upper()} : {present}/{total} traduits ({pct:.0f} %), dont {review} à relire.")
