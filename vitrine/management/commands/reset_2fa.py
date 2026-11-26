"""Réinitialise la double authentification d'un utilisateur (téléphone perdu, sans code de secours).

À sa prochaine connexion, il enregistrera de nouveau son application. Nécessite
un accès au serveur : c'est volontaire, pour qu'un attaquant ne puisse pas le faire.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = "Réinitialise la double authentification d'un utilisateur."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, username, **opts):
        try:
            user = get_user_model().objects.get(username=username)
        except get_user_model().DoesNotExist:
            raise CommandError(f"Utilisateur inconnu : {username}")
        n = TOTPDevice.objects.filter(user=user).delete()[0] + StaticDevice.objects.filter(user=user).delete()[0]
        self.stdout.write(f"Double authentification réinitialisée pour {username} ({n} élément(s) supprimé(s)).")
