"""Formulaires publics, traduits par les textes du site et protégés contre les abus."""
import hashlib
import io
import re
import time

from django import forms
from django.conf import settings
from django.core import signing
from django.core.files.uploadedfile import SimpleUploadedFile

from vitrine.texts import get_text

from . import models as m

PHONE_RE = re.compile(r"^\+?[0-9 ().-]{9,20}$")
SIGNER_SALT = "sm-form-ts"


def _choices(lang, group, values):
    return [(v, get_text(f"choice.{group}.{v}", lang)) for v in values]


# ---------- Documents ----------

ALLOWED = {
    ".pdf": ("application/pdf", [b"%PDF-"]),
    ".jpg": ("image/jpeg", [b"\xff\xd8\xff"]),
    ".jpeg": ("image/jpeg", [b"\xff\xd8\xff"]),
    ".png": ("image/png", [b"\x89PNG\r\n\x1a\n"]),
}


class UploadError(Exception):
    pass


def check_upload(upload):
    """Contrôle et nettoie un fichier envoyé. Retourne (contenu, mime, extension).

    - taille maximale ; extension et signature réelle du fichier concordantes ;
    - les images sont ré-encodées : métadonnées (position GPS du téléphone,
      etc.) supprimées et contenu caché éventuel éliminé.
    """
    name = (upload.name or "").lower()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    if ext not in ALLOWED:
        raise UploadError("type")
    if upload.size > settings.UPLOAD_MAX_BYTES:
        raise UploadError("size")
    data = upload.read()
    mime, magics = ALLOWED[ext]
    if not any(data.startswith(sig) for sig in magics):
        raise UploadError("type")
    if mime.startswith("image/"):
        from PIL import Image, UnidentifiedImageError

        try:
            img = Image.open(io.BytesIO(data))
            img.verify()
            img = Image.open(io.BytesIO(data))
            img.load()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise UploadError("type")
        if img.width * img.height > 40_000_000:
            raise UploadError("size")
        out = io.BytesIO()
        if mime == "image/jpeg":
            img.convert("RGB").save(out, "JPEG", quality=88)
        else:
            img.save(out, "PNG", optimize=True)
        data = out.getvalue()
    return data, mime, ext


# ---------- Base ----------

class SiteForm(forms.Form):
    """Formulaire de base : libellés traduits, pot de miel, jeton horodaté signé."""

    website = forms.CharField(required=False)  # pot de miel : invisible pour un humain
    ts = forms.CharField(widget=forms.HiddenInput)

    full_name = forms.CharField(max_length=120)
    phone = forms.CharField(max_length=30)
    email = forms.EmailField(required=False)
    consent = forms.BooleanField()
    heard_from = forms.ChoiceField(required=False)

    form_key = "base"
    file_fields = {}  # nom du champ -> type de document

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, **kwargs)
        self.lang = lang
        if not self.is_bound:
            self.initial["ts"] = signing.dumps(int(time.time()), salt=SIGNER_SALT)
        self.cleaned_files = {}
        tr = lambda k: get_text(k, lang)  # noqa: E731
        for name, f in self.fields.items():
            if name in ("website", "ts"):
                continue
            f.label = tr(f"form.{name}.label")
            f.error_messages = {
                "required": tr("form.error.required"),
                "invalid": tr("form.error.invalid"),
                "invalid_choice": tr("form.error.invalid"),
                "max_length": tr("form.error.too_long"),
                "min_value": tr("form.error.invalid"),
                "max_value": tr("form.error.invalid"),
            }
            if isinstance(f.widget, (forms.TextInput, forms.EmailInput, forms.Textarea, forms.NumberInput, forms.URLInput)):
                f.widget.attrs.setdefault("autocomplete", "on")
        self.fields["consent"].label = tr("form.consent.label")
        self.fields["heard_from"].choices = [("", "—")] + _choices(lang, "heard", [v for v, _ in m.HEARD_FROM])
        # Toujours en dernière position, juste avant le consentement.
        self.fields["heard_from"] = self.fields.pop("heard_from")
        self.fields["phone"].widget.attrs.update({"inputmode": "tel", "autocomplete": "tel", "placeholder": "+243 …"})
        self.fields["full_name"].widget.attrs["autocomplete"] = "name"
        self.fields["email"].widget.attrs["autocomplete"] = "email"
        self.fields["website"].widget.attrs.update({"tabindex": "-1", "autocomplete": "off"})
        for name in self.file_fields:
            self.fields[name].widget.attrs["accept"] = ".pdf,.jpg,.jpeg,.png"
            self.fields[name].help_text = tr("form.file.help")

    # --- anti-abus ---
    def is_spam(self):
        """Vrai si le pot de miel est rempli ou si l'envoi est trop rapide/trop ancien."""
        if self.data.get("website"):
            return True
        try:
            started = signing.loads(self.data.get("ts", ""), salt=SIGNER_SALT)
        except signing.BadSignature:
            return True
        elapsed = time.time() - int(started)
        return not (settings.FORM_MIN_SECONDS <= elapsed <= settings.FORM_MAX_SECONDS)

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = re.sub(r"\D", "", phone)
        if not PHONE_RE.match(phone) or not 9 <= len(digits) <= 15:
            raise forms.ValidationError(get_text("form.error.phone", self.lang))
        return phone

    def clean(self):
        cleaned = super().clean()
        for name, kind in self.file_fields.items():
            upload = cleaned.get(name)
            if not upload:
                continue
            try:
                data, mime, ext = check_upload(upload)
            except UploadError as exc:
                self.add_error(name, get_text(f"form.error.file_{exc}", self.lang))
                continue
            self.cleaned_files[name] = (kind, upload.name[:200], data, mime, ext)
        return cleaned

    def save(self, model, request, ip_hash, origin=None, **extra):
        from django.contrib.contenttypes.models import ContentType
        from django.utils import timezone

        data = {k: v for k, v in self.cleaned_data.items() if k not in ("website", "ts") and k not in self.file_fields}
        for k, v in list(data.items()):
            if isinstance(v, list):
                data[k] = ",".join(v)
        obj = model.objects.create(language=self.lang, ip_hash=ip_hash, **(origin or {}), **data, **extra)
        ct = ContentType.objects.get_for_model(model)
        for name, (kind, original, content, mime, ext) in self.cleaned_files.items():
            doc = m.PrivateDocument(
                content_type=ct, object_id=obj.pk, kind=kind, original_name=original, mime=mime,
                size=len(content), sha256=hashlib.sha256(content).hexdigest(), uploaded_at=timezone.now(),
            )
            doc.file.save(f"document{ext}", SimpleUploadedFile(f"document{ext}", content, mime), save=False)
            doc.save()
        return obj


def _file_field():
    return forms.FileField(required=False)


# ---------- Formulaires ----------

class DriverForm(SiteForm):
    form_key = "driver"
    commune = forms.CharField(max_length=80)
    has_license = forms.TypedChoiceField(coerce=lambda v: v == "yes", widget=forms.RadioSelect)
    license_categories = forms.CharField(max_length=40, required=False)
    experience_years = forms.IntegerField(min_value=0, max_value=60)
    vehicle_experience = forms.MultipleChoiceField(widget=forms.CheckboxSelectMultiple, required=False)
    availability = forms.ChoiceField()
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), max_length=2000, required=False)
    doc_license = _file_field()
    doc_id = _file_field()
    file_fields = {"doc_license": "license", "doc_id": "id"}

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["has_license"].choices = _choices(lang, "yesno", ["yes", "no"])
        self.fields["vehicle_experience"].choices = _choices(lang, "vehicle", [v for v, _ in m.VEHICLE_CATEGORIES])
        self.fields["availability"].choices = _choices(lang, "availability", ["full", "part", "weekend"])
        self.fields["experience_years"].widget.attrs["inputmode"] = "numeric"


class OwnerForm(SiteForm):
    form_key = "owner"
    owner_type = forms.ChoiceField(widget=forms.RadioSelect)
    company_name = forms.CharField(max_length=120, required=False)
    commune = forms.CharField(max_length=80)
    vehicle_categories = forms.MultipleChoiceField(widget=forms.CheckboxSelectMultiple)
    vehicle_count = forms.IntegerField(min_value=1, max_value=500)
    has_driver = forms.ChoiceField(widget=forms.RadioSelect)
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), max_length=2000, required=False)
    doc_vehicle = _file_field()
    file_fields = {"doc_vehicle": "vehicle"}

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["owner_type"].choices = _choices(lang, "owner_type", ["person", "company"])
        self.fields["vehicle_categories"].choices = _choices(lang, "vehicle", [v for v, _ in m.VEHICLE_CATEGORIES])
        self.fields["has_driver"].choices = _choices(lang, "has_driver", ["yes", "partly", "no"])
        self.fields["vehicle_count"].widget.attrs["inputmode"] = "numeric"


class BusinessForm(SiteForm):
    form_key = "business"
    company_name = forms.CharField(max_length=160)
    job_title = forms.CharField(max_length=100, required=False)
    sector = forms.CharField(max_length=100, required=False)
    needs = forms.MultipleChoiceField(widget=forms.CheckboxSelectMultiple)
    frequency = forms.ChoiceField()
    area = forms.CharField(max_length=200, required=False)
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 5}), max_length=3000)

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["needs"].choices = _choices(lang, "need", ["staff", "parcels", "goods", "dedicated", "other"])
        self.fields["frequency"].choices = _choices(lang, "frequency", ["once", "weekly", "daily", "unknown"])
        self.fields["email"].required = True


class ContactForm(SiteForm):
    form_key = "contact"
    subject = forms.ChoiceField()
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 5}), max_length=3000)

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["subject"].choices = _choices(lang, "subject", ["info", "client", "partner", "press", "other"])


class JobForm(SiteForm):
    form_key = "job"
    desired_role = forms.CharField(max_length=120, required=False)
    profile_url = forms.URLField(required=False)
    message = forms.CharField(widget=forms.Textarea(attrs={"rows": 5}), max_length=3000)
    doc_cv = _file_field()
    file_fields = {"doc_cv": "cv"}

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["email"].required = True


class WaitlistForm(SiteForm):
    form_key = "waitlist"
    profile = forms.ChoiceField(widget=forms.RadioSelect)
    commune = forms.CharField(max_length=80, required=False)

    def __init__(self, *args, lang="fr", **kwargs):
        super().__init__(*args, lang=lang, **kwargs)
        self.fields["profile"].choices = _choices(lang, "profile", ["client", "driver", "owner", "business"])


FORMS = {
    "driver": (DriverForm, m.DriverApplication),
    "owner": (OwnerForm, m.OwnerApplication),
    "business": (BusinessForm, m.BusinessRequest),
    "contact": (ContactForm, m.ContactMessage),
    "job": (JobForm, m.JobApplication),
    "waitlist": (WaitlistForm, m.WaitlistSignup),
}
