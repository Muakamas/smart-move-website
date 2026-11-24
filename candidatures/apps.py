from django.apps import AppConfig


class CandidaturesConfig(AppConfig):
    name = "candidatures"
    verbose_name = "Demandes et candidatures"

    def ready(self):
        from . import signals  # noqa: F401
