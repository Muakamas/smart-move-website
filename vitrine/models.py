"""Contenus administrables du site.

Règle multilingue unique pour tout le site :
- chaque texte existe en fr (référence, obligatoire), en et ln (facultatifs) ;
- une traduction absente est remplacée par le français, et la page l'indique ;
- chaque traduction porte un indicateur « à relire » tant qu'un humain
  qualifié ne l'a pas validée.
"""
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from .i18n import DEFAULT_LANG


def localized(obj, field, lang):
    """Valeur d'un champ traduit et indicateur de repli sur le français."""
    value = getattr(obj, f"{field}_{lang}", "") or ""
    if value.strip():
        return value, False
    return getattr(obj, f"{field}_{DEFAULT_LANG}", "") or "", lang != DEFAULT_LANG


class Text(models.Model):
    """Un texte de l'interface ou d'une page, identifié par une clé stable."""

    key = models.CharField("clé", max_length=120, unique=True, help_text="Ex. home.hero.title. Ne pas modifier : utilisée par les gabarits.")
    group = models.CharField("page / rubrique", max_length=40, db_index=True, editable=False)
    fr = models.TextField("français (référence)")
    en = models.TextField("anglais", blank=True)
    ln = models.TextField("lingala", blank=True)
    en_review = models.BooleanField("anglais à relire", default=True)
    ln_review = models.BooleanField("lingala à relire", default=True)
    note = models.CharField("contexte pour le traducteur", max_length=300, blank=True)
    # Empreinte du texte de départ chargé en dernier : permet de mettre à jour les textes
    # que l'équipe n'a pas modifiés, sans jamais écraser ceux qu'elle a modifiés.
    seed_hash = models.CharField(max_length=64, blank=True, editable=False)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        ordering = ["key"]
        verbose_name = "texte du site"
        verbose_name_plural = "textes du site (traductions)"

    def save(self, *args, **kwargs):
        self.group = self.key.split(".")[0]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.key

    def content_hash(self):
        import hashlib

        return hashlib.sha256("\x1f".join([self.fr, self.en, self.ln]).encode()).hexdigest()


class SiteSettings(models.Model):
    """Coordonnées et interrupteurs du site (un seul enregistrement)."""

    APP_WAITLIST = "waitlist"
    APP_AVAILABLE = "available"
    APP_STATUS = [(APP_WAITLIST, "Pas encore publique : liste d'attente"), (APP_AVAILABLE, "Ouverte au public : boutons « Ouvrir l'application »")]

    contact_email = models.EmailField("e-mail public", blank=True)
    contact_phone = models.CharField("téléphone public", max_length=30, blank=True)
    whatsapp = models.CharField("WhatsApp (numéro international)", max_length=30, blank=True)
    address = models.CharField("adresse publique", max_length=200, blank=True)
    opening_hours_fr = models.CharField("horaires du service client (fr)", max_length=120, blank=True)
    opening_hours_en = models.CharField("horaires (en)", max_length=120, blank=True)
    opening_hours_ln = models.CharField("horaires (ln)", max_length=120, blank=True)
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    app_status = models.CharField("état de l'application", max_length=20, choices=APP_STATUS, default=APP_WAITLIST)
    android_url = models.URLField("lien Google Play", blank=True)
    ios_url = models.URLField("lien App Store", blank=True)
    web_app_url = models.URLField(
        "adresse de l'application", blank=True,
        help_text="Ex. https://app.smartmovecongo.com — jamais l'adresse de test.",
    )
    google_site_verification = models.CharField(
        "code de vérification Google Search Console", max_length=100, blank=True,
        help_text="Seulement le code (contenu de la balise meta google-site-verification).",
    )
    bing_site_verification = models.CharField(
        "code de vérification Bing Webmaster Tools", max_length=100, blank=True,
        help_text="Seulement le code (contenu de la balise meta msvalidate.01).",
    )
    show_indicative_prices = models.BooleanField(
        "afficher des tarifs indicatifs", default=False,
        help_text="À n'activer qu'après validation des tarifs par le fondateur.",
    )
    notify_emails = models.CharField(
        "e-mails internes à prévenir", max_length=300, blank=True,
        help_text="Séparés par des virgules. Reçoivent un avis (sans pièce jointe) à chaque nouvelle demande.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "réglages du site"
        verbose_name_plural = "réglages du site"

    def __str__(self):
        return "Réglages du site"

    def clean(self):
        from urllib.parse import urlparse

        if self.web_app_url:
            parsed = urlparse(self.web_app_url)
            if parsed.scheme != "https":
                raise ValidationError({"web_app_url": "L'adresse de l'application doit commencer par https://"})
            if (parsed.hostname or "").startswith(("test.", "staging.", "recette.", "demo.")):
                raise ValidationError({"web_app_url": "Adresse de test : le site public doit renvoyer vers l'application officielle."})
        if self.app_status == self.APP_AVAILABLE and not self.web_app_url:
            raise ValidationError({"app_status": "Renseignez d'abord l'adresse de l'application."})

    @property
    def app_open(self):
        """L'application est ouverte au public : les boutons du site y mènent directement."""
        return self.app_status == self.APP_AVAILABLE and bool(self.web_app_url)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @property
    def whatsapp_url(self):
        digits = "".join(c for c in self.whatsapp if c.isdigit())
        return f"https://wa.me/{digits}" if digits else ""

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class PublishedQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Article(models.Model):
    CATEGORY = [("company", "Entreprise"), ("service", "Services"), ("partners", "Partenaires"), ("community", "Communauté")]

    slug = models.SlugField("adresse", max_length=120, unique=True, help_text="Identique dans les trois langues.")
    category = models.CharField("rubrique", max_length=20, choices=CATEGORY, default="company")
    title_fr = models.CharField("titre (fr)", max_length=160)
    title_en = models.CharField("titre (en)", max_length=160, blank=True)
    title_ln = models.CharField("titre (ln)", max_length=160, blank=True)
    summary_fr = models.TextField("résumé (fr)", max_length=400)
    summary_en = models.TextField("résumé (en)", max_length=400, blank=True)
    summary_ln = models.TextField("résumé (ln)", max_length=400, blank=True)
    body_fr = models.TextField("texte (fr)", help_text="Paragraphes séparés par une ligne vide. « ## » pour un intertitre, « - » pour une liste, **gras**.")
    body_en = models.TextField("texte (en)", blank=True)
    body_ln = models.TextField("texte (ln)", blank=True)
    image = models.ImageField("image", upload_to="actualites/", blank=True)
    image_alt_fr = models.CharField("description de l'image (fr)", max_length=160, blank=True)
    published_at = models.DateTimeField("date de publication", default=timezone.now)
    is_published = models.BooleanField("publié", default=False)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "actualité"
        verbose_name_plural = "actualités"

    def __str__(self):
        return self.title_fr

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title_fr)[:120]
        super().save(*args, **kwargs)


class FAQItem(models.Model):
    CATEGORY = [
        ("general", "Général"),
        ("clients", "Clients"),
        ("drivers", "Chauffeurs"),
        ("owners", "Propriétaires"),
        ("business", "Entreprises"),
        ("safety", "Sécurité"),
    ]
    category = models.CharField("thème", max_length=20, choices=CATEGORY, default="general")
    question_fr = models.CharField("question (fr)", max_length=250)
    question_en = models.CharField("question (en)", max_length=250, blank=True)
    question_ln = models.CharField("question (ln)", max_length=250, blank=True)
    answer_fr = models.TextField("réponse (fr)")
    answer_en = models.TextField("réponse (en)", blank=True)
    answer_ln = models.TextField("réponse (ln)", blank=True)
    order = models.PositiveIntegerField("ordre", default=100)
    is_published = models.BooleanField("publiée", default=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["category", "order", "id"]
        verbose_name = "question fréquente"
        verbose_name_plural = "questions fréquentes"

    def __str__(self):
        return self.question_fr


class Zone(models.Model):
    """Zone de couverture. Seules les zones publiées apparaissent, avec leur état réel."""

    STATUS = [
        ("active", "Service disponible"),
        ("launching", "Lancement progressif"),
        ("planned", "À l'étude"),
    ]
    name = models.CharField("nom", max_length=80)
    parent = models.ForeignKey("self", verbose_name="ville", null=True, blank=True, on_delete=models.CASCADE, related_name="areas")
    status = models.CharField("état", max_length=20, choices=STATUS, default="planned")
    note_fr = models.CharField("précision (fr)", max_length=200, blank=True)
    note_en = models.CharField("précision (en)", max_length=200, blank=True)
    note_ln = models.CharField("précision (ln)", max_length=200, blank=True)
    order = models.PositiveIntegerField("ordre", default=100)
    is_published = models.BooleanField("publiée", default=False)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "zone de couverture"
        verbose_name_plural = "zones de couverture"

    def __str__(self):
        return f"{self.parent} — {self.name}" if self.parent_id else self.name


class LegalPage(models.Model):
    KEYS = [
        ("mentions", "Mentions légales"),
        ("privacy", "Politique de confidentialité"),
        ("cookies", "Cookies"),
        ("terms", "Conditions d'utilisation du site"),
    ]
    key = models.CharField("page", max_length=20, choices=KEYS, unique=True)
    title_fr = models.CharField("titre (fr)", max_length=120)
    title_en = models.CharField("titre (en)", max_length=120, blank=True)
    title_ln = models.CharField("titre (ln)", max_length=120, blank=True)
    body_fr = models.TextField("texte (fr)")
    body_en = models.TextField("texte (en)", blank=True)
    body_ln = models.TextField("texte (ln)", blank=True)
    legal_validated = models.BooleanField(
        "validé par un juriste", default=False,
        help_text="Tant que ce n'est pas coché, la page affiche « version provisoire ».",
    )
    updated_at = models.DateTimeField("dernière mise à jour", auto_now=True)

    class Meta:
        ordering = ["key"]
        verbose_name = "page légale"
        verbose_name_plural = "pages légales"

    def __str__(self):
        return self.get_key_display()

    @property
    def slug(self):
        return self.key


class JobOffer(models.Model):
    CONTRACT = [("cdi", "CDI"), ("cdd", "CDD"), ("internship", "Stage"), ("freelance", "Prestation")]

    slug = models.SlugField("adresse", max_length=120, unique=True)
    title_fr = models.CharField("intitulé (fr)", max_length=160)
    title_en = models.CharField("intitulé (en)", max_length=160, blank=True)
    title_ln = models.CharField("intitulé (ln)", max_length=160, blank=True)
    department = models.CharField("service", max_length=80, blank=True)
    location = models.CharField("lieu", max_length=80, default="Kinshasa")
    contract = models.CharField("contrat", max_length=20, choices=CONTRACT, default="cdi")
    description_fr = models.TextField("description (fr)")
    description_en = models.TextField("description (en)", blank=True)
    description_ln = models.TextField("description (ln)", blank=True)
    closes_on = models.DateField("date limite", null=True, blank=True)
    is_published = models.BooleanField("publiée", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "offre d'emploi"
        verbose_name_plural = "offres d'emploi"

    def __str__(self):
        return self.title_fr

    def clean(self):
        if self.closes_on and self.is_published and self.closes_on < timezone.localdate():
            raise ValidationError("La date limite est passée : dépubliez l'offre ou changez la date.")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title_fr)[:120]
        super().save(*args, **kwargs)

    @property
    def is_open(self):
        return self.is_published and (self.closes_on is None or self.closes_on >= timezone.localdate())


class SeedLog(models.Model):
    """Contenus de départ déjà livrés une fois : une question supprimée par l'équipe n'est jamais recréée."""

    kind = models.CharField(max_length=20)
    key = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("kind", "key")]
        verbose_name = "contenu de départ livré"
        verbose_name_plural = "contenus de départ livrés"
