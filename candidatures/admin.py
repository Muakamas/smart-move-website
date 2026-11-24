import csv

from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline
from django.http import HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from . import models as m


class DocumentInline(GenericTabularInline):
    model = m.PrivateDocument
    extra = 0
    can_delete = True
    fields = ["kind", "original_name", "size_kb", "uploaded_at", "download"]
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    @admin.display(description="taille")
    def size_kb(self, obj):
        return f"{obj.size / 1024:.0f} Ko"

    @admin.display(description="fichier")
    def download(self, obj):
        if not obj.pk:
            return "—"
        return format_html('<a href="{}">Télécharger</a>', reverse("private-document", args=[obj.pk]))


def _set_status(status, label):
    @admin.action(description=f"Marquer : {label}")
    def action(modeladmin, request, queryset):
        n = queryset.update(status=status, updated_at=timezone.now())
        modeladmin.message_user(request, f"{n} demande(s) mise(s) à jour.")

    action.__name__ = f"mark_{status}"
    return action


@admin.action(description="Exporter la sélection (CSV)")
def export_csv(modeladmin, request, queryset):
    model = queryset.model
    fields = [f for f in model._meta.fields if f.name not in ("ip_hash",)]
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{model._meta.model_name}-{timezone.localdate()}.csv"'
    response.write("﻿")  # ouverture correcte des accents dans Excel
    writer = csv.writer(response, delimiter=";")
    writer.writerow([str(f.verbose_name) for f in fields])
    for obj in queryset:
        writer.writerow([getattr(obj, f"get_{f.name}_display")() if f.choices else getattr(obj, f.name) for f in fields])
    return response


ORIGIN_FIELDS = ["heard_from", "source", "medium", "campaign"]


class SubmissionAdmin(admin.ModelAdmin):
    """Les données envoyées par le public sont en lecture seule ; l'équipe gère l'état et les notes."""

    base_list = ["full_name", "phone", "status", "language", "created_at"]
    list_filter = ["status", "language", ("created_at", admin.DateFieldListFilter), "heard_from", "source", "campaign"]
    search_fields = ["full_name", "phone", "email"]
    date_hierarchy = "created_at"
    inlines = [DocumentInline]
    actions = [_set_status(k, v) for k, v in m.STATUS] + [export_csv]
    list_per_page = 50

    def get_list_display(self, request):
        return self.base_list + list(getattr(self, "extra_list", []))

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields if f.name not in ("status", "internal_notes")]

    def get_fieldsets(self, request, obj=None):
        skip = {"id", "status", "internal_notes", "ip_hash", "updated_at", *ORIGIN_FIELDS}
        public = [f.name for f in self.model._meta.fields if f.name not in skip]
        return [
            ("Suivi par l'équipe", {"fields": ["status", "internal_notes"]}),
            ("Informations envoyées", {"fields": public}),
            ("Origine de la demande", {"fields": ORIGIN_FIELDS, "classes": ["collapse"]}),
        ]

    def has_add_permission(self, request):
        return False


@admin.register(m.DriverApplication)
class DriverAdmin(SubmissionAdmin):
    extra_list = ["commune", "has_license", "experience_years"]
    list_filter = SubmissionAdmin.list_filter + ["has_license", "availability"]


@admin.register(m.OwnerApplication)
class OwnerAdmin(SubmissionAdmin):
    extra_list = ["owner_type", "vehicle_categories", "vehicle_count"]
    list_filter = SubmissionAdmin.list_filter + ["owner_type", "has_driver"]


@admin.register(m.BusinessRequest)
class BusinessAdmin(SubmissionAdmin):
    extra_list = ["company_name", "needs", "frequency"]
    search_fields = SubmissionAdmin.search_fields + ["company_name"]


@admin.register(m.ContactMessage)
class ContactAdmin(SubmissionAdmin):
    extra_list = ["subject"]
    list_filter = SubmissionAdmin.list_filter + ["subject"]


@admin.register(m.JobApplication)
class JobApplicationAdmin(SubmissionAdmin):
    extra_list = ["job", "desired_role"]
    list_filter = SubmissionAdmin.list_filter + ["job"]


@admin.register(m.WaitlistSignup)
class WaitlistAdmin(SubmissionAdmin):
    extra_list = ["profile", "commune"]
    list_filter = SubmissionAdmin.list_filter + ["profile"]
    inlines = []
