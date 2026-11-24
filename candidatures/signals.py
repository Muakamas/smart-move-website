from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import PrivateDocument


@receiver(post_delete, sender=PrivateDocument)
def _delete_file(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)
