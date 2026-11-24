from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Text
from .texts import clear_cache


@receiver([post_save, post_delete], sender=Text)
def _texts_changed(**kwargs):
    clear_cache()
