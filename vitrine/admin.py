import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
from django.utils.text import Truncator

from . import models as m

admin.site.site_header = "SMART MOVE — Administration du site"
admin.site.site_title = "SMART MOVE — site"
admin.site.index_title = "Gestion du site web"


class MissingTranslationFilter(admin.SimpleListFilter):
    title = "traduction manquante"
    parameter_name = "missing"

    def lookups(self, request, model_admin):
        return [("en", "Anglais manquant"), ("ln", "Lingala manquant")]

    def queryset(self, request, queryset):
        if self.value() in ("en", "ln"):
            return queryset.filter(**{self.value(): ""})
        return queryset


@admin.action(description="Exporter pour relecture (CSV)")
def export_texts(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="textes-site-{timezone.localdate()}.csv"'
    response.write("﻿")
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["key", "note", "fr", "en", "ln", "en_review", "ln_review"])
    for t in queryset:
        writer.writerow([t.key, t.note, t.fr, t.en, t.ln, int(t.en_review), int(t.ln_review)])
    return response


@admin.action(description="Lingala : marquer comme relu et validé")
def validate_ln(modeladmin, request, queryset):
    n = queryset.exclude(ln="").update(ln_review=False)
    modeladmin.message_user(request, f"{n} texte(s) lingala validé(s).")


@admin.action(description="Anglais : marquer comme relu et validé")
def validate_en(modeladmin, request, queryset):
    n = queryset.exclude(en="").update(en_review=False)
    modeladmin.message_user(request, f"{n} texte(s) anglais validé(s).")


@admin.register(m.Text)
class TextAdmin(admin.ModelAdmin):
    list_display = ["key", "fr_short", "has_en", "has_ln", "en_review", "ln_review", "updated_at"]
    list_filter = ["group", MissingTranslationFilter, "ln_review", "en_review"]
    search_fields = ["key", "fr", "en", "ln"]
    readonly_fields = ["key", "group", "note", "updated_at"]
    fields = ["key", "note", "fr", "en", "en_review", "ln", "ln_review", "updated_at"]
    actions = [export_texts, validate_ln, validate_en]
    list_per_page = 100

    def has_add_permission(self, request):
        # Les clés sont créées par le code (gabarits) ; l'équipe modifie les textes.
        return request.user.is_superuser

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields if obj else ["group", "updated_at"]

    @admin.display(description="français")
    def fr_short(self, obj):
        return Truncator(obj.fr).chars(70)

    @admin.display(description="EN", boolean=True)
    def has_en(self, obj):
        return bool(obj.en.strip())

    @admin.display(description="LN", boolean=True)
    def has_ln(self, obj):
        return bool(obj.ln.strip())


@admin.register(m.SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = [
        ("Coordonnées publiques", {"fields": ["contact_email", "contact_phone", "whatsapp", "address",
                                              "opening_hours_fr", "opening_hours_en", "opening_hours_ln"]}),
        ("Réseaux sociaux", {"fields": ["facebook_url", "instagram_url", "linkedin_url", "tiktok_url"]}),
        ("Application", {"fields": ["app_status", "web_app_url", "android_url", "ios_url"],
                         "description": "L'application SMART MOVE est une application web installable : son adresse suffit. "
                                        "Les liens des magasins d'applications sont facultatifs."}),
        ("Référencement", {"fields": ["google_site_verification", "bing_site_verification"]}),
        ("Contenus sensibles", {"fields": ["show_indicative_prices"]}),
        ("Avis internes", {"fields": ["notify_emails"]}),
    ]

    def has_add_permission(self, request):
        return not m.SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


class TranslatedAdmin(admin.ModelAdmin):
    @admin.display(description="EN", boolean=True)
    def has_en(self, obj):
        return bool(getattr(obj, self.check_field + "_en"))

    @admin.display(description="LN", boolean=True)
    def has_ln(self, obj):
        return bool(getattr(obj, self.check_field + "_ln"))


@admin.register(m.Article)
class ArticleAdmin(TranslatedAdmin):
    check_field = "title"
    list_display = ["title_fr", "category", "published_at", "is_published", "has_en", "has_ln"]
    list_filter = ["is_published", "category"]
    search_fields = ["title_fr", "title_en", "title_ln"]
    prepopulated_fields = {"slug": ["title_fr"]}
    date_hierarchy = "published_at"
    fieldsets = [
        (None, {"fields": ["is_published", "published_at", "category", "slug", "image", "image_alt_fr"]}),
        ("Français", {"fields": ["title_fr", "summary_fr", "body_fr"]}),
        ("English", {"fields": ["title_en", "summary_en", "body_en"], "classes": ["collapse"]}),
        ("Lingála", {"fields": ["title_ln", "summary_ln", "body_ln"], "classes": ["collapse"]}),
    ]


@admin.register(m.FAQItem)
class FAQAdmin(TranslatedAdmin):
    check_field = "question"
    list_display = ["question_fr", "category", "order", "is_published", "has_en", "has_ln"]
    list_editable = ["order", "is_published"]
    list_filter = ["category", "is_published"]
    search_fields = ["question_fr", "answer_fr"]
    fieldsets = [
        (None, {"fields": ["category", "order", "is_published"]}),
        ("Français", {"fields": ["question_fr", "answer_fr"]}),
        ("English", {"fields": ["question_en", "answer_en"]}),
        ("Lingála", {"fields": ["question_ln", "answer_ln"]}),
    ]


@admin.register(m.Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ["__str__", "status", "order", "is_published"]
    list_editable = ["status", "order", "is_published"]
    list_filter = ["status", "is_published", "parent"]


@admin.register(m.LegalPage)
class LegalAdmin(TranslatedAdmin):
    check_field = "body"
    list_display = ["__str__", "legal_validated", "updated_at", "has_en", "has_ln"]
    fieldsets = [
        (None, {"fields": ["key", "legal_validated"]}),
        ("Français", {"fields": ["title_fr", "body_fr"]}),
        ("English", {"fields": ["title_en", "body_en"], "classes": ["collapse"]}),
        ("Lingála", {"fields": ["title_ln", "body_ln"], "classes": ["collapse"]}),
    ]


@admin.register(m.JobOffer)
class JobOfferAdmin(TranslatedAdmin):
    check_field = "title"
    list_display = ["title_fr", "department", "contract", "closes_on", "is_published", "has_en", "has_ln"]
    list_filter = ["is_published", "contract"]
    prepopulated_fields = {"slug": ["title_fr"]}
    fieldsets = [
        (None, {"fields": ["is_published", "slug", "department", "location", "contract", "closes_on"]}),
        ("Français", {"fields": ["title_fr", "description_fr"]}),
        ("English", {"fields": ["title_en", "description_en"], "classes": ["collapse"]}),
        ("Lingála", {"fields": ["title_ln", "description_ln"], "classes": ["collapse"]}),
    ]
