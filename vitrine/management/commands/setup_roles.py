"""Crée les trois rôles de l'administration (idempotent).

- Éditeur du site : textes, traductions, actualités, FAQ, zones, offres, pages légales, réglages.
- Recrutement : candidatures chauffeurs, propriétaires, candidatures professionnelles et documents.
- Commercial : demandes d'entreprises, messages de contact, liste d'attente.
Le fondateur garde un compte « superutilisateur ».
"""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

ROLES = {
    "Éditeur du site": {
        "vitrine": ["text", "article", "faqitem", "zone", "legalpage", "joboffer", "sitesettings"],
    },
    "Recrutement": {
        "candidatures": ["driverapplication", "ownerapplication", "jobapplication", "privatedocument"],
    },
    "Commercial": {
        "candidatures": ["businessrequest", "contactmessage", "waitlistsignup"],
    },
}
# Les demandes reçues ne se créent pas à la main ; on peut les consulter, les suivre, les supprimer.
SUBMISSION_ACTIONS = ["view", "change", "delete"]
CONTENT_ACTIONS = ["view", "add", "change", "delete"]


class Command(BaseCommand):
    help = "Crée ou met à jour les rôles de l'administration."

    def handle(self, *args, **opts):
        for name, apps in ROLES.items():
            group, _ = Group.objects.get_or_create(name=name)
            perms = []
            for app, models in apps.items():
                actions = CONTENT_ACTIONS if app == "vitrine" else SUBMISSION_ACTIONS
                for model in models:
                    for action in actions:
                        perms.append(Permission.objects.get(content_type__app_label=app, codename=f"{action}_{model}"))
            group.permissions.set(perms)
            self.stdout.write(f"Rôle « {name} » : {len(perms)} permission(s).")
