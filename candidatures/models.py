"""Demandes reçues par le site : candidatures, demandes d'entreprises, messages.

Chaque demande suit le même cycle simple (Nouveau → En cours → Contacté →
Retenu / Non retenu → Archivé). Les documents joints sont stockés hors du
dossier public et ne sont lisibles que depuis l'administration.
"""
import uuid
from pathlib import Path

from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.functional import LazyObject

STATUS = [
    ("new", "Nouveau"),
    ("in_progress", "En cours d'examen"),
    ("contacted", "Contacté"),
    ("accepted", "Retenu"),
    ("declined", "Non retenu"),
    ("archived", "Archivé"),
]

COMMUNES_HELP = "Commune ou quartier indiqué par la personne (texte libre)."


class _NoUrlStorage(FileSystemStorage):
    def url(self, name):
        raise ValueError("Document privé : aucune adresse publique. Passer par l'administration.")


class PrivateStorage(LazyObject):
    """Stockage hors du dossier public, sans adresse web possible."""

    def _setup(self):
        # Lisible uniquement par l'utilisateur du site (jamais par le serveur web).
        self._wrapped = _NoUrlStorage(
            location=settings.PRIVATE_MEDIA_ROOT, file_permissions_mode=0o600, directory_permissions_mode=0o700,
        )


private_storage = PrivateStorage()


def get_private_storage():
    return private_storage


def _private_path(instance, filename):
    ext = Path(filename).suffix.lower()
    return f"{instance.uploaded_at:%Y/%m}/{uuid.uuid4().hex}{ext}"


class PrivateDocument(models.Model):
    KIND = [
        ("license", "Permis de conduire"),
        ("id", "Pièce d'identité"),
        ("vehicle", "Document du véhicule"),
        ("cv", "CV"),
        ("other", "Autre"),
    ]
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    submission = GenericForeignKey("content_type", "object_id")
    kind = models.CharField("type", max_length=20, choices=KIND)
    file = models.FileField(storage=get_private_storage, upload_to=_private_path, max_length=200)
    original_name = models.CharField("nom d'origine", max_length=200)
    mime = models.CharField(max_length=60)
    size = models.PositiveIntegerField("taille (octets)")
    sha256 = models.CharField(max_length=64)
    uploaded_at = models.DateTimeField(auto_now_add=False)

    class Meta:
        verbose_name = "document privé"
        verbose_name_plural = "documents privés"
        indexes = [models.Index(fields=["content_type", "object_id"])]

    def __str__(self):
        return f"{self.get_kind_display()} — {self.original_name}"


HEARD_FROM = [
    ("facebook", "Facebook"),
    ("whatsapp", "WhatsApp"),
    ("tiktok", "TikTok"),
    ("instagram", "Instagram"),
    ("linkedin", "LinkedIn"),
    ("friend", "Bouche-à-oreille"),
    ("search", "Recherche sur Internet"),
    ("field", "Sur le terrain (véhicule, affiche, événement)"),
    ("other", "Autre"),
]


class Submission(models.Model):
    """Champs communs à toutes les demandes."""

    full_name = models.CharField("nom complet", max_length=120)
    phone = models.CharField("téléphone", max_length=30)
    email = models.EmailField("e-mail", blank=True)
    language = models.CharField("langue du site", max_length=2)
    consent = models.BooleanField("consentement donné", default=False)
    status = models.CharField("état", max_length=20, choices=STATUS, default="new", db_index=True)
    internal_notes = models.TextField("notes internes", blank=True)
    created_at = models.DateTimeField("reçu le", auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField("mis à jour le", auto_now=True)
    ip_hash = models.CharField("empreinte réseau", max_length=32, editable=False)
    # Origine (voir docs/07_RESEAUX_SOCIAUX.md) : déclarée par la personne, et mesurée par le lien suivi.
    heard_from = models.CharField("nous a connus par (déclaré)", max_length=20, choices=HEARD_FROM, blank=True, db_index=True)
    source = models.CharField("source mesurée", max_length=60, blank=True, db_index=True,
                              help_text="utm_source du lien suivi, ou réseau social d'où vient la visite.")
    medium = models.CharField("canal mesuré", max_length=60, blank=True)
    campaign = models.CharField("campagne", max_length=80, blank=True, db_index=True)
    documents = GenericRelation(PrivateDocument)

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.created_at:%d/%m/%Y})"


VEHICLE_CATEGORIES = [
    ("tricycle", "Tricycle"),
    ("moto", "Moto"),
    ("car", "Voiture"),
    ("minibus", "Minibus"),
    ("van", "Camionnette / pick-up"),
    ("truck", "Camion"),
    ("other", "Autre"),
]


class DriverApplication(Submission):
    commune = models.CharField("commune / quartier", max_length=80, help_text=COMMUNES_HELP)
    has_license = models.BooleanField("a un permis de conduire")
    license_categories = models.CharField("catégories de permis", max_length=40, blank=True)
    experience_years = models.PositiveSmallIntegerField("années d'expérience")
    vehicle_experience = models.CharField("véhicules déjà conduits", max_length=200, blank=True)
    availability = models.CharField("disponibilité", max_length=20)
    message = models.TextField("message", blank=True, max_length=2000)

    class Meta(Submission.Meta):
        verbose_name = "candidature chauffeur"
        verbose_name_plural = "candidatures chauffeurs"


class OwnerApplication(Submission):
    owner_type = models.CharField("type de propriétaire", max_length=20)
    company_name = models.CharField("entreprise", max_length=120, blank=True)
    commune = models.CharField("commune / quartier", max_length=80, help_text=COMMUNES_HELP)
    vehicle_categories = models.CharField("catégories de véhicules", max_length=200)
    vehicle_count = models.PositiveSmallIntegerField("nombre de véhicules")
    has_driver = models.CharField("chauffeur disponible", max_length=20)
    message = models.TextField("message", blank=True, max_length=2000)

    class Meta(Submission.Meta):
        verbose_name = "candidature propriétaire de véhicule"
        verbose_name_plural = "candidatures propriétaires de véhicules"


class BusinessRequest(Submission):
    company_name = models.CharField("entreprise / organisation", max_length=160)
    job_title = models.CharField("fonction", max_length=100, blank=True)
    sector = models.CharField("secteur", max_length=100, blank=True)
    needs = models.CharField("besoins", max_length=200)
    frequency = models.CharField("fréquence", max_length=20)
    area = models.CharField("zones concernées", max_length=200, blank=True)
    message = models.TextField("description du besoin", max_length=3000)

    class Meta(Submission.Meta):
        verbose_name = "demande entreprise"
        verbose_name_plural = "demandes entreprises"


class ContactMessage(Submission):
    subject = models.CharField("sujet", max_length=20)
    message = models.TextField("message", max_length=3000)

    class Meta(Submission.Meta):
        verbose_name = "message de contact"
        verbose_name_plural = "messages de contact"


class JobApplication(Submission):
    job = models.ForeignKey("vitrine.JobOffer", verbose_name="offre", null=True, blank=True, on_delete=models.SET_NULL)
    desired_role = models.CharField("poste souhaité (candidature spontanée)", max_length=120, blank=True)
    profile_url = models.URLField("lien de profil", blank=True)
    message = models.TextField("motivation", max_length=3000)

    class Meta(Submission.Meta):
        verbose_name = "candidature professionnelle"
        verbose_name_plural = "candidatures professionnelles"


class WaitlistSignup(Submission):
    profile = models.CharField("profil", max_length=20)
    commune = models.CharField("commune / quartier", max_length=80, blank=True)

    class Meta(Submission.Meta):
        verbose_name = "inscription liste d'attente"
        verbose_name_plural = "liste d'attente de l'application"


SUBMISSION_MODELS = [DriverApplication, OwnerApplication, BusinessRequest, ContactMessage, JobApplication, WaitlistSignup]


def _reset_private_storage(*, setting, **kwargs):
    if setting == "PRIVATE_MEDIA_ROOT":
        from django.utils.functional import empty

        private_storage._wrapped = empty


from django.core.signals import setting_changed  # noqa: E402

setting_changed.connect(_reset_private_storage)
