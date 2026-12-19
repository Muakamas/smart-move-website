"""Apply the founder-confirmed public contact settings without touching other fields."""
from django.core.management.base import BaseCommand

from vitrine.models import SiteSettings


class Command(BaseCommand):
    help = "Configure les coordonnées publiques confirmées de SMART MOVE."

    def handle(self, *args, **options):
        settings = SiteSettings.load()
        values = {
            "contact_phone": "+243 816 873 691",
            "whatsapp": "+243 816 873 691",
            "contact_email": "contact@smartmovecongo.com",
            "opening_hours_fr": "Lundi–samedi, 7h–19h",
        }
        changed = []
        for field, value in values.items():
            if getattr(settings, field) != value:
                setattr(settings, field, value)
                changed.append(field)
        if changed:
            settings.save(update_fields=changed + ["updated_at"])
        self.stdout.write(self.style.SUCCESS(
            "Coordonnées publiques configurées : " + ", ".join(values.keys())
        ))
        self.stdout.write(
            "Adresse et réseaux sociaux inchangés : leurs valeurs exactes restent à confirmer."
        )
