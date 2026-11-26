"""Données de DÉMONSTRATION pour tester le site en local. Jamais en production.

Tout ce qui est créé est marqué « [DÉMO] » (ou une adresse commençant par « demo- »)
et peut être retiré avec : python manage.py load_demo_data --remove
"""
import random
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from candidatures import models as c
from vitrine.models import Article, JobOffer, SiteSettings

MARK = "[DÉMO]"

ORIGINS = [
    ("facebook", "social", "lancement-2026-11", "facebook"),
    ("facebook", "paid", "recrutement-chauffeurs-2026-12", "facebook"),
    ("whatsapp", "message", "chaine-2026-12", "whatsapp"),
    ("linkedin", "social", "entreprises-2026-12", "linkedin"),
    ("affiche", "print", "qr-vehicules", "field"),
    ("", "", "", "friend"),
    ("", "", "", ""),
]


class Command(BaseCommand):
    help = "Crée (ou retire avec --remove) des données de démonstration. Développement uniquement."

    def add_arguments(self, parser):
        parser.add_argument("--remove", action="store_true")

    @transaction.atomic
    def handle(self, *args, remove=False, **opts):
        if not settings.DEBUG:
            raise CommandError("Refusé : données de démonstration interdites hors développement (SM_DEBUG=1).")
        removed = sum(m.objects.filter(full_name__startswith=MARK).delete()[0] for m in c.SUBMISSION_MODELS)
        removed += Article.objects.filter(slug__startswith="demo-").delete()[0]
        removed += JobOffer.objects.filter(slug__startswith="demo-").delete()[0]
        if remove:
            s = SiteSettings.load()
            if s.contact_email == "contact@example.invalid":
                s.contact_email = s.whatsapp = s.facebook_url = s.linkedin_url = ""
                s.save()
            self.stdout.write(f"{removed} élément(s) de démonstration retiré(s).")
            return

        rnd = random.Random(42)
        now = timezone.now()
        Article.objects.create(
            slug="demo-bienvenue", category="company", is_published=True, published_at=now - timedelta(days=2),
            title_fr=f"{MARK} Bienvenue sur le site de SMART MOVE",
            title_en=f"{MARK} Welcome to the SMART MOVE website",
            summary_fr="Article d'exemple pour tester la rubrique Actualités.",
            summary_en="Sample article to test the News section.",
            body_fr="## Un exemple d'actualité\n\nCe texte sert uniquement à tester l'affichage.\n\n- Point un\n- Point deux\n\n**Rien de ceci n'est une annonce réelle.**",
            body_en="## A sample news item\n\nThis text is only for testing the layout.",
        )
        JobOffer.objects.create(
            slug="demo-responsable-operations", is_published=True, department="Opérations", contract="cdi",
            title_fr=f"{MARK} Responsable des opérations", title_en=f"{MARK} Operations manager",
            description_fr="## Offre d'exemple\n\nCette offre sert uniquement à tester la rubrique Carrières.\n\n- Mission un\n- Mission deux",
            closes_on=timezone.localdate() + timedelta(days=30),
        )

        def origin():
            src, med, camp, heard = rnd.choice(ORIGINS)
            return {"source": src, "medium": med, "campaign": camp, "heard_from": heard}

        def common(i):
            return {
                "full_name": f"{MARK} Personne {i}", "phone": f"+243 81 000 {1000 + i}", "email": f"demo{i}@example.invalid",
                "language": rnd.choice(["fr", "fr", "ln", "en"]), "consent": True, "ip_hash": "demo",
                "status": rnd.choice(["new", "new", "in_progress", "contacted", "accepted", "declined"]), **origin(),
            }

        n = 0
        for i in range(1, 9):
            c.DriverApplication.objects.create(**common(i), commune=rnd.choice(["Gombe", "Lingwala", "Limete", "Ngaliema"]),
                                               has_license=True, experience_years=rnd.randint(1, 12),
                                               vehicle_experience="tricycle,moto", availability="full"); n += 1
        for i in range(10, 13):
            c.OwnerApplication.objects.create(**common(i), owner_type="person", commune="Kintambo", vehicle_categories="car",
                                              vehicle_count=rnd.randint(1, 4), has_driver="yes"); n += 1
        for i in range(20, 23):
            c.BusinessRequest.objects.create(**common(i), company_name=f"{MARK} Entreprise {i}", needs="staff,parcels",
                                             frequency="weekly", message="Demande d'exemple."); n += 1
        for i in range(30, 33):
            c.ContactMessage.objects.create(**common(i), subject="info", message="Message d'exemple."); n += 1
        for i in range(40, 52):
            c.WaitlistSignup.objects.create(**common(i), profile=rnd.choice(["client", "client", "driver", "owner"])); n += 1
        c.JobApplication.objects.create(**common(60), desired_role="Opérations", message="Candidature d'exemple."); n += 1

        s = SiteSettings.load()
        if not s.contact_email:
            s.contact_email = "contact@example.invalid"
            s.whatsapp = "+243 81 000 0000"
            s.facebook_url = "https://www.facebook.com/"
            s.linkedin_url = "https://www.linkedin.com/"
            s.save()
        self.stdout.write(f"Démonstration : {n} demandes, 1 actualité, 1 offre d'emploi créées (marquées {MARK}).")
        self.stdout.write("À retirer avec : python manage.py load_demo_data --remove")
