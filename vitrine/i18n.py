"""Langues et adresses du site public.

Une seule source pour : les langues proposées, la langue de référence (fr),
et l'adresse de chaque page dans chaque langue. Ajouter une langue = ajouter
une entrée à LANGUAGES, une colonne dans les modèles traduits et les slugs ici.
"""

LANGUAGES = {
    "fr": {"name": "Français", "short": "FR", "html": "fr", "og": "fr_FR"},
    "en": {"name": "English", "short": "EN", "html": "en", "og": "en_US"},
    "ln": {"name": "Lingála", "short": "LN", "html": "ln", "og": "ln_CD"},
}
DEFAULT_LANG = "fr"
LANG_CODES = tuple(LANGUAGES)

# Clé de page -> adresse par langue. Le lingala reprend les adresses françaises
# en attendant une décision (voir docs/05_DECISIONS_EN_ATTENTE.md, D-12).
ROUTES = {
    "home": {"fr": "", "en": "", "ln": ""},
    "about": {"fr": "a-propos", "en": "about", "ln": "a-propos"},
    "services": {"fr": "services", "en": "services", "ln": "services"},
    "fleet": {"fr": "smart-move-fleet", "en": "smart-move-fleet", "ln": "smart-move-fleet"},
    "marketplace": {"fr": "smart-move-marketplace", "en": "smart-move-marketplace", "ln": "smart-move-marketplace"},
    "how": {"fr": "comment-ca-marche", "en": "how-it-works", "ln": "comment-ca-marche"},
    "safety": {"fr": "securite-et-confiance", "en": "safety-and-trust", "ln": "securite-et-confiance"},
    "drivers": {"fr": "devenir-chauffeur", "en": "become-a-driver", "ln": "devenir-chauffeur"},
    "owners": {"fr": "proprietaires-de-vehicules", "en": "vehicle-owners", "ln": "proprietaires-de-vehicules"},
    "business": {"fr": "entreprises", "en": "business", "ln": "entreprises"},
    "coverage": {"fr": "tarifs-et-zones", "en": "pricing-and-coverage", "ln": "tarifs-et-zones"},
    "help": {"fr": "aide", "en": "help", "ln": "aide"},
    "news": {"fr": "actualites", "en": "news", "ln": "actualites"},
    "careers": {"fr": "carrieres", "en": "careers", "ln": "carrieres"},
    "contact": {"fr": "contact", "en": "contact", "ln": "contact"},
    "app": {"fr": "application", "en": "app", "ln": "application"},
    "legal": {"fr": "legal", "en": "legal", "ln": "legal"},
}


def normalize_lang(code):
    code = (code or "").lower()[:2]
    return code if code in LANGUAGES else DEFAULT_LANG


def path_for(route, lang, *extra):
    """Adresse d'une page (« /fr/a-propos/ »). extra = segments supplémentaires."""
    slug = ROUTES[route][lang]
    parts = [lang] + ([slug] if slug else []) + [str(e) for e in extra if e]
    return "/" + "/".join(parts) + "/"


def best_lang_from_header(header):
    """Choisit fr/en/ln depuis l'en-tête Accept-Language ; français par défaut."""
    for part in (header or "").split(","):
        code = part.split(";")[0].strip().lower()[:2]
        if code in LANGUAGES:
            return code
    return DEFAULT_LANG
