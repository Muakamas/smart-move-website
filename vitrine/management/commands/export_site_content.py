"""Exporte les textes de la base vers content/texts.json (sauvegarde et suivi des versions)."""
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from vitrine.models import Text


class Command(BaseCommand):
    help = "Exporte les textes du site au format de content/texts.json."

    def add_arguments(self, parser):
        parser.add_argument("--output", default=str(Path(settings.BASE_DIR) / "content" / "texts.json"))

    def handle(self, *args, output, **opts):
        data = {t.key: {"fr": t.fr, "en": t.en, "ln": t.ln, "note": t.note} for t in Text.objects.order_by("key")}
        Path(output).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        self.stdout.write(f"{len(data)} textes exportés vers {output}")
