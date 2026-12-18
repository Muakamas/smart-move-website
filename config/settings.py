"""Réglages du site web SMART MOVE.

Toutes les valeurs sensibles ou propres à un serveur viennent de variables
d'environnement préfixées SM_ (voir .env.example). Le site est totalement
indépendant de la plateforme opérationnelle : base, comptes et secrets séparés.
"""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path):
    """Lit un fichier .env simple (CLE=valeur) sans dépendance supplémentaire."""
    if not path.exists():
        return
    raw = path.read_bytes()
    # Windows PowerShell 5 écrit « echo X > .env » en UTF-16 : on accepte les deux.
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig", errors="replace")
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv(BASE_DIR / ".env")


def _env(name, default=None):
    return os.environ.get(f"SM_{name}", default)


def _env_bool(name, default=False):
    return _env(name, "1" if default else "0").strip().lower() in {"1", "true", "yes", "oui"}


def _env_list(name, default=""):
    return [v.strip() for v in _env(name, default).split(",") if v.strip()]


DEBUG = _env_bool("DEBUG", False)
TESTING = False  # passé à True par le lanceur de tests (voir config/test_runner.py)

DATA_DIR = Path(_env("DATA_DIR", str(BASE_DIR / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _secret_key():
    key = _env("SECRET_KEY")
    if key:
        return key
    if not DEBUG:
        raise RuntimeError("SM_SECRET_KEY est obligatoire en production (SM_DEBUG=0).")
    # Développement : clé aléatoire conservée localement, jamais versionnée.
    path = DATA_DIR / ".dev_key"
    if not path.exists():
        path.write_text(secrets.token_urlsafe(50))
    return path.read_text().strip()


SECRET_KEY = _secret_key()
IP_SALT = _env("IP_SALT") or SECRET_KEY

# Adresse officielle du site (ex. smartmovecongo.com) : toute autre adresse autorisée (www…)
# y est redirigée de façon permanente, pour que Google n'indexe qu'une seule adresse.
CANONICAL_HOST = _env("CANONICAL_HOST", "").strip().lower()

ALLOWED_HOSTS = _env_list("ALLOWED_HOSTS", "localhost,127.0.0.1" if DEBUG else "")
CSRF_TRUSTED_ORIGINS = _env_list("CSRF_TRUSTED_ORIGINS")

# Préproduction : tout le site derrière un mot de passe, non indexé (vide = site public).
PREVIEW_PASSWORD = _env("PREVIEW_PASSWORD", "")

# Double authentification obligatoire pour l'administration (activée par défaut hors développement).
REQUIRE_2FA = _env_bool("REQUIRE_2FA", not DEBUG)
OTP_TOTP_ISSUER = "SMART MOVE"

# Adresses IP autorisées à ouvrir l'administration (facultatif ; ex. « 41.243.0.0/16,102.1.2.3 »).
# Vide = toutes, avec mot de passe + double authentification.
ADMIN_ALLOWED_IPS = _env_list("ADMIN_ALLOWED_IPS")
# Contact sécurité publié dans /.well-known/security.txt (sinon l'e-mail public des réglages, sinon la page Contact).
SECURITY_CONTACT = _env("SECURITY_CONTACT", "")

# Adresse de l'administration : non devinable, configurable par serveur.
ADMIN_PATH = _env("ADMIN_PATH", "gestion/").strip("/") + "/"

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "django_otp.plugins.otp_static",
    "vitrine.apps.VitrineConfig",
    "candidatures.apps.CandidaturesConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "vitrine.middleware.SecurityHeadersMiddleware",
    "vitrine.middleware.CanonicalHostMiddleware",
    "vitrine.preview.PreviewGateMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "vitrine.twofa.RequireTwoFactorMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "vitrine.middleware.SiteLanguageMiddleware",
    "vitrine.middleware.AdminIPAllowlistMiddleware",
    "vitrine.middleware.AdminLoginThrottleMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "vitrine.context_processors.site",
            ],
            "builtins": ["vitrine.templatetags.sm"],
        },
    }
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DATA_DIR / "site.sqlite3",
        "OPTIONS": {
            "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;",
            "transaction_mode": "IMMEDIATE",
        },
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache"
        if not DEBUG
        else "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": str(DATA_DIR / "cache"),
        "TIMEOUT": 3600,
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Langue de l'administration et des messages techniques de Django.
# Les langues du site public (fr, en, ln) sont gérées par vitrine/i18n.py.
LANGUAGE_CODE = "fr"
USE_I18N = True
TIME_ZONE = "Africa/Kinshasa"
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(_env("STATIC_ROOT", str(BASE_DIR / "staticfiles")))
STORAGES = {
    # Images publiques (actualités) : lisibles par le serveur web (Caddy ou nginx).
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"file_permissions_mode": 0o644, "directory_permissions_mode": 0o755},
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
    },
}

# Médias publics (images des actualités) : servis par le serveur web.
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(_env("MEDIA_ROOT", str(DATA_DIR / "media")))
# Documents des candidats : JAMAIS servis directement. Lecture uniquement par
# l'administration, après contrôle des droits (candidatures/views.py).
PRIVATE_MEDIA_ROOT = DATA_DIR / "private"

# Limites des envois.
UPLOAD_MAX_BYTES = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 3 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024
DATA_UPLOAD_MAX_NUMBER_FIELDS = 200

# Anti-abus des formulaires.
FORM_MIN_SECONDS = 3
FORM_MAX_SECONDS = 4 * 3600
# Par formulaire et par adresse IP. Volontairement large : à Kinshasa, de nombreux abonnés mobiles
# partagent la même adresse IP publique. Les vraies barrières sont le champ piège et le délai minimum.
FORM_RATE_PER_HOUR = 20
ADMIN_LOGIN_MAX_ATTEMPTS = 10
ADMIN_LOGIN_WINDOW_SECONDS = 15 * 60

# Sessions et cookies.
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 8 * 3600
SESSION_EXPIRE_AT_BROWSER_CLOSE = True   # sessions = administration uniquement : fermées avec le navigateur
SESSION_COOKIE_NAME = "sm_session"
CSRF_COOKIE_SAMESITE = "Lax"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = _env_bool("SSL_REDIRECT", True)
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = int(_env("HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Courriel (notifications internes uniquement ; aucun envoi aux visiteurs en V1).
if _env("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = _env("EMAIL_HOST")
    EMAIL_PORT = int(_env("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = _env("EMAIL_USER", "")
    EMAIL_HOST_PASSWORD = _env("EMAIL_PASSWORD", "")
    EMAIL_USE_TLS = True
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend" if DEBUG else (
        "django.core.mail.backends.dummy.EmailBackend"
    )
DEFAULT_FROM_EMAIL = _env("EMAIL_FROM", "site@localhost")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "smartmove": {"handlers": ["console"], "level": "INFO"},
        "django.security": {"handlers": ["console"], "level": "WARNING"},
    },
}
