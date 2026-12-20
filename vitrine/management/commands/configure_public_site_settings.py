"""Apply founder-confirmed public contact and profile settings."""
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
            "opening_hours_en": "Monday–Saturday, 7 am–7 pm",
            "opening_hours_ln": "Lundi–samedi, 7h–19h",
            "address": "Limete, 1ère Rue, n° 5444, Kinshasa, République démocratique du Congo",
            "instagram_url": "https://www.instagram.com/smartmove.sm/",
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
            "Les autres réseaux sociaux, l'adresse de l'hébergeur et les références RCCM/Identification nationale ne sont pas renseignés faute d'informations confirmées."
        )
