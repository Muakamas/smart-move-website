from django.apps import AppConfig


class VitrineConfig(AppConfig):
    name = "vitrine"
    verbose_name = "Contenus du site"

    def ready(self):
        from . import signals  # noqa: F401
