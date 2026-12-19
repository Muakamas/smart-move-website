"""Tests du site SMART MOVE : pages, langues, formulaires, sécurité, règles de communication."""
import io
import json
import re
import shutil
import tempfile
import time
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core import signing
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings

from candidatures.forms import SIGNER_SALT
from candidatures.models import BusinessRequest, ContactMessage, DriverApplication, PrivateDocument, WaitlistSignup
from vitrine import markup
from vitrine.i18n import LANGUAGES, ROUTES, path_for
from vitrine.models import Article, Text

TMP = tempfile.mkdtemp(prefix="sm-test-")


def png_bytes():
    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (40, 30), (0, 115, 198)).save(buf, "PNG")
    return buf.getvalue()


@override_settings(PRIVATE_MEDIA_ROOT=Path(TMP) / "private", MEDIA_ROOT=Path(TMP) / "media")
class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_site_content", verbosity=0, stdout=io.StringIO())
        call_command("setup_roles", stdout=io.StringIO())

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP, ignore_errors=True)

    def setUp(self):
        cache.clear()

    def ts(self, age=10):
        return signing.dumps(int(time.time()) - age, salt=SIGNER_SALT)


class PagesTests(Base):
    def test_every_page_renders_in_every_language_without_missing_text(self):
        for lang in LANGUAGES:
            for route in ROUTES:
                with self.subTest(lang=lang, route=route):
                    r = self.client.get(path_for(route, lang))
                    self.assertEqual(r.status_code, 200)
                    body = r.content.decode()
                    self.assertNotRegex(body, r"\[[a-z0-9_]+\.[a-z0-9_.]+\]", "texte manquant")
                    self.assertIn(f'<html lang="{lang}"', body)
                    for other in LANGUAGES:
                        self.assertIn(f'hreflang="{other}"', body)

    def test_detail_pages(self):
        Article.objects.create(slug="lancement", title_fr="Lancement", summary_fr="Résumé", body_fr="## Titre\n\nTexte", is_published=True)
        Article.objects.create(slug="brouillon", title_fr="Brouillon", summary_fr="x", body_fr="x", is_published=False)
        self.assertEqual(self.client.get("/fr/actualites/lancement/").status_code, 200)
        self.assertEqual(self.client.get("/en/news/lancement/").status_code, 200)
        self.assertEqual(self.client.get("/fr/actualites/brouillon/").status_code, 404)
        self.assertEqual(self.client.get("/fr/legal/privacy/").status_code, 200)

    def test_root_redirects_by_browser_language(self):
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en-US,en;q=0.9")
        self.assertRedirects(r, "/en/", fetch_redirect_response=False)
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="de")
        self.assertRedirects(r, "/fr/", fetch_redirect_response=False)

    def test_language_choice_is_remembered(self):
        self.client.get("/ln/")
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en")
        self.assertRedirects(r, "/ln/", fetch_redirect_response=False)

    def test_missing_translation_falls_back_to_french_with_notice(self):
        t = Text.objects.get(key="home.hero.lead")
        t.ln = ""
        t.save()
        body = self.client.get("/ln/").content.decode()
        self.assertIn(t.fr[:40], body)
        self.assertIn("fallback-notice", body)
        self.assertNotIn("fallback-notice", self.client.get("/fr/").content.decode())

    def test_text_edit_is_visible_immediately(self):
        self.client.get("/fr/")
        Text.objects.filter(key="home.hero.eyebrow").update(fr="x")  # update() ne déclenche pas le signal
        t = Text.objects.get(key="home.hero.eyebrow")
        t.fr = "Nouvelle accroche"
        t.save()
        self.assertContains(self.client.get("/fr/"), "Nouvelle accroche")

    def test_sitemap_and_robots(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/en/how-it-works/", xml)
        self.assertIn('hreflang="ln"', xml)
        robots = self.client.get("/robots.txt").content.decode()
        self.assertIn(f"Disallow: /{settings.ADMIN_PATH}", robots)

    def test_404_is_branded(self):
        r = self.client.get("/en/does-not-exist/")
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, "Page not found", status_code=404)


class FormTests(Base):
    def driver_data(self, **extra):
        data = {
            "form": "driver", "ts": self.ts(), "website": "", "full_name": "Jean Mbala", "phone": "+243 81 234 5678",
            "email": "", "commune": "Gombe", "has_license": "yes", "experience_years": "4",
            "vehicle_experience": ["tricycle", "moto"], "availability": "full", "consent": "on",
        }
        data.update(extra)
        return data

    def test_driver_application_with_document_is_saved_privately(self):
        upload = SimpleUploadedFile("permis.png", png_bytes(), content_type="image/png")
        r = self.client.post("/fr/devenir-chauffeur/", self.driver_data(doc_license=upload))
        self.assertRedirects(r, "/fr/devenir-chauffeur/?envoye=1#formulaire", fetch_redirect_response=False)
        app = DriverApplication.objects.get()
        self.assertEqual(app.vehicle_experience, "tricycle,moto")
        self.assertTrue(app.has_license)
        self.assertEqual(app.language, "fr")
        self.assertEqual(len(app.ip_hash), 32)
        doc = PrivateDocument.objects.get()
        path = Path(doc.file.path)
        self.assertTrue(path.is_relative_to(settings.PRIVATE_MEDIA_ROOT))
        self.assertFalse(path.is_relative_to(settings.MEDIA_ROOT))
        self.assertNotIn("permis", path.name)  # nom aléatoire
        self.assertTrue(path.read_bytes().startswith(b"\x89PNG"))
        self.assertContains(self.client.get("/fr/devenir-chauffeur/?envoye=1"), "form.sent" if False else "bien été envoyée")

    def test_fake_file_is_rejected(self):
        upload = SimpleUploadedFile("permis.pdf", b"MZ\x90\x00 programme", content_type="application/pdf")
        r = self.client.post("/fr/devenir-chauffeur/", self.driver_data(doc_license=upload))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "PDF, JPG ou PNG uniquement")
        self.assertFalse(DriverApplication.objects.exists())

    def test_invalid_phone_and_missing_consent(self):
        data = self.driver_data(phone="abc")
        data.pop("consent")
        r = self.client.post("/en/become-a-driver/", data)
        self.assertContains(r, "Invalid phone number")
        self.assertContains(r, "This field is required.")
        self.assertFalse(DriverApplication.objects.exists())

    def test_honeypot_and_too_fast_submissions_are_silently_dropped(self):
        r = self.client.post("/fr/devenir-chauffeur/", self.driver_data(website="http://spam"))
        self.assertEqual(r.status_code, 302)
        r = self.client.post("/fr/devenir-chauffeur/", self.driver_data(ts=self.ts(age=0)))
        self.assertEqual(r.status_code, 302)
        r = self.client.post("/fr/devenir-chauffeur/", self.driver_data(ts="forged"))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(DriverApplication.objects.exists())

    def test_rate_limit(self):
        data = {"form": "waitlist", "full_name": "A B", "phone": "+243812345678", "profile": "client", "consent": "on", "website": ""}
        for _ in range(settings.FORM_RATE_PER_HOUR):
            self.client.post("/fr/application/", dict(data, ts=self.ts()))
        r = self.client.post("/fr/application/", dict(data, ts=self.ts()))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Trop d")
        self.assertEqual(WaitlistSignup.objects.count(), settings.FORM_RATE_PER_HOUR)

    def test_business_and_contact_forms(self):
        r = self.client.post("/en/business/", {
            "form": "business", "ts": self.ts(), "full_name": "Marie K", "phone": "+243 99 000 1111", "email": "m@example.com",
            "company_name": "ACME", "needs": ["staff", "goods"], "frequency": "weekly", "message": "Besoin", "consent": "on"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(BusinessRequest.objects.get().needs, "staff,goods")
        r = self.client.post("/ln/contact/", {
            "form": "contact", "ts": self.ts(), "full_name": "Paul", "phone": "0812345678", "subject": "info", "message": "Mbote", "consent": "on"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ContactMessage.objects.get().language, "ln")

    def test_html_is_escaped_in_admin_markup(self):
        html = markup.render("<script>alert(1)</script>\n\n**gras**\n\n- a\n- b")
        self.assertNotIn("<script>", html)
        self.assertIn("<strong>gras</strong>", html)
        self.assertIn("<ul><li>a</li><li>b</li></ul>", html)


class SecurityTests(Base):
    def make_doc(self):
        upload = SimpleUploadedFile("id.png", png_bytes(), content_type="image/png")
        FormTests.driver_data(self)
        self.client.post("/fr/devenir-chauffeur/", FormTests.driver_data(self, doc_id=upload))
        cache.clear()
        return PrivateDocument.objects.get()

    def test_documents_require_the_right_role(self):
        doc = self.make_doc()
        url = f"/{settings.ADMIN_PATH}documents/{doc.pk}/"
        self.assertEqual(self.client.get(url).status_code, 302)  # anonyme -> connexion
        commercial = User.objects.create_user("com", password="Mot de passe test 1!", is_staff=True)
        commercial.groups.add(Group.objects.get(name="Commercial"))
        self.client.force_login(commercial)
        self.assertEqual(self.client.get(url).status_code, 403)
        recruiter = User.objects.create_user("rec", password="Mot de passe test 1!", is_staff=True)
        recruiter.groups.add(Group.objects.get(name="Recrutement"))
        self.client.force_login(recruiter)
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r["Content-Disposition"])
        self.assertEqual(r["Cache-Control"], "no-store")

    def test_private_files_have_no_public_url(self):
        doc = self.make_doc()
        with self.assertRaises(ValueError):
            doc.file.url  # noqa: B018

    def test_admin_lives_at_configured_path_only(self):
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get(f"/{settings.ADMIN_PATH}").status_code, 302)

    def test_security_headers(self):
        r = self.client.get("/fr/")
        self.assertIn("script-src 'self'", r["Content-Security-Policy"])
        self.assertNotIn("unsafe-inline", r["Content-Security-Policy"])
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertIn("geolocation=()", r["Permissions-Policy"])

    def test_no_inline_styles_or_scripts_in_public_pages(self):
        for route in ROUTES:
            body = self.client.get(path_for(route, "fr")).content.decode()
            self.assertNotIn(' style="', body, route)
            # Seuls les blocs de données JSON-LD (jamais exécutés) sont admis en ligne.
            self.assertIsNone(re.search(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/ld\+json")', body), route)

    def test_admin_login_is_throttled(self):
        url = f"/{settings.ADMIN_PATH}login/"
        for _ in range(settings.ADMIN_LOGIN_MAX_ATTEMPTS):
            self.client.post(url, {"username": "x", "password": "y"})
        r = self.client.post(url, {"username": "x", "password": "y"})
        self.assertEqual(r.status_code, 429)


class CommunicationRulesTests(Base):
    """Garde-fou : aucune promesse non vérifiée dans les textes publics (cahier des charges §7)."""

    FORBIDDEN = [
        r"24\s*/\s*7", r"24\s*h\s*/\s*24", r"7\s*j\s*/\s*7", r"100\s*%", r"garanti", r"guarantee",
        r"temps réel", r"real[- ]time", r"suivi gps", r"gps tracking", r"partout en rdc", r"dans toute l'afrique",
        r"leader", r"numéro 1", r"n°\s*1", r"versement journalier", r"recette journalière",
    ]

    def test_texts_contain_no_unverified_promises(self):
        content = json.loads((Path(settings.BASE_DIR) / "content" / "texts.json").read_text(encoding="utf-8"))
        content.update({f"seed:{i}": v for i, v in enumerate([json.loads((Path(settings.BASE_DIR) / "content" / "seed.json").read_text(encoding="utf-8"))])})
        blob = json.dumps(content, ensure_ascii=False).lower()
        for pattern in self.FORBIDDEN:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, blob), pattern)

    def test_brand_rules(self):
        blob = (Path(settings.BASE_DIR) / "content" / "texts.json").read_text(encoding="utf-8")
        self.assertNotIn("SMM", blob)  # abréviation interdite (docs V1.0)
        self.assertIn("MOBILITY MADE SMART", self.client.get("/fr/").content.decode())

    def test_every_text_has_three_languages(self):
        content = json.loads((Path(settings.BASE_DIR) / "content" / "texts.json").read_text(encoding="utf-8"))
        for key, v in content.items():
            with self.subTest(key=key):
                self.assertTrue(v["fr"].strip() and v["en"].strip() and v["ln"].strip())


class SocialAndOriginTests(Base):
    """Étape 2 : origine des demandes, images de partage, WhatsApp."""

    def waitlist(self, path="/fr/application/", **extra):
        data = {"form": "waitlist", "ts": self.ts(), "full_name": "A B", "phone": "+243812345678",
                "profile": "client", "consent": "on", "website": ""}
        data.update(extra)
        return self.client.post(path, data)

    def test_tracked_link_is_attached_to_the_request(self):
        self.client.get("/fr/?utm_source=Facebook&utm_medium=paid&utm_campaign=Recrutement Dec")
        self.client.get("/fr/devenir-chauffeur/")  # navigation sans paramètres
        self.waitlist(heard_from="friend")
        w = WaitlistSignup.objects.get()
        self.assertEqual((w.source, w.medium, w.campaign), ("facebook", "paid", "recrutement-dec"))
        self.assertEqual(w.heard_from, "friend")

    def test_first_contact_is_kept(self):
        self.client.get("/fr/?utm_source=linkedin&utm_medium=social")
        self.client.get("/fr/?utm_source=tiktok&utm_medium=social")
        self.waitlist()
        self.assertEqual(WaitlistSignup.objects.get().source, "linkedin")

    def test_social_referrer_without_tracked_link(self):
        self.client.get("/fr/", HTTP_REFERER="https://l.facebook.com/l.php?u=x")
        self.waitlist()
        w = WaitlistSignup.objects.get()
        self.assertEqual((w.source, w.medium), ("facebook", "social"))

    def test_no_origin_and_forged_cookie(self):
        self.client.cookies["sm_src"] = "forged"
        self.waitlist()
        w = WaitlistSignup.objects.get()
        self.assertEqual((w.source, w.heard_from), ("", ""))

    def test_invalid_heard_from_is_rejected(self):
        r = self.waitlist(heard_from="hacker")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(WaitlistSignup.objects.exists())

    def test_share_images_exist_for_every_page_and_language(self):
        from vitrine.share import theme_for

        for lang in LANGUAGES:
            for route in ROUTES:
                with self.subTest(lang=lang, route=route):
                    path = Path(settings.BASE_DIR) / "static" / "img" / "share" / f"{theme_for(route)}-{lang}.png"
                    self.assertTrue(path.exists(), path)
        body = self.client.get("/en/become-a-driver/").content.decode()
        self.assertIn("img/share/drivers-en.png", body)
        self.assertIn('property="og:description"', body)
        self.assertIn('name="twitter:card" content="summary_large_image"', body)

    def test_whatsapp_button_appears_when_configured(self):
        from vitrine.models import SiteSettings

        self.assertNotIn("wa.me", self.client.get("/fr/contact/").content.decode())
        s = SiteSettings.load()
        s.whatsapp = "+243 81 234 5678"
        s.save()
        self.assertContains(self.client.get("/fr/contact/"), "https://wa.me/243812345678")

    def test_origin_page_and_link_builder(self):
        url = f"/{settings.ADMIN_PATH}origine-des-demandes/"
        self.assertEqual(self.client.get(url).status_code, 302)
        editor = User.objects.create_user("ed", password="Mot de passe test 1!", is_staff=True)
        editor.groups.add(Group.objects.get(name="Éditeur du site"))
        self.client.force_login(editor)
        self.assertEqual(self.client.get(url).status_code, 403)
        sales = User.objects.create_user("sales", password="Mot de passe test 1!", is_staff=True)
        sales.groups.add(Group.objects.get(name="Commercial"))
        self.client.force_login(sales)
        r = self.client.get(url, {"page": "drivers", "lang": "ln", "source": "tiktok", "medium": "paid", "campaign": "Chauffeurs Déc"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "/ln/devenir-chauffeur/?utm_source=tiktok&amp;utm_medium=paid&amp;utm_campaign=chauffeurs-dec")
        self.assertNotContains(r, "Candidatures chauffeurs :")  # le rôle Commercial ne voit pas le recrutement


class LocalSetupTests(TestCase):
    """Démarrage local : fichier .env écrit par Windows PowerShell, données de démonstration."""

    def test_env_file_in_utf16_is_read(self):
        import os

        from config.settings import _load_dotenv

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / ".env"
            path.write_bytes("SM_TEST_UTF16=oui\r\n".encode("utf-16"))  # ce que fait « echo … > .env » sous PowerShell 5
            os.environ.pop("SM_TEST_UTF16", None)
            _load_dotenv(path)
            self.assertEqual(os.environ.pop("SM_TEST_UTF16"), "oui")

    def test_demo_data_refused_outside_development(self):
        from django.core.management.base import CommandError

        with self.assertRaises(CommandError):  # les tests tournent avec DEBUG=False
            call_command("load_demo_data", stdout=io.StringIO())


@override_settings(REQUIRE_2FA=True)
class TwoFactorTests(Base):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_superuser("chef", "c@example.invalid", "Mot de passe test 1!")
        self.client.force_login(self.user)
        self.admin = f"/{settings.ADMIN_PATH}"
        self.url = f"{self.admin}double-authentification/"

    def current_code(self, device):
        from django_otp.oath import TOTP

        totp = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
        totp.time = time.time()
        return f"{totp.token():06d}"

    def test_admin_requires_second_factor(self):
        r = self.client.get(self.admin)
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r["Location"].startswith(self.url))
        # Les documents privés sont aussi derrière le second facteur.
        self.assertEqual(self.client.get(f"{self.admin}documents/1/").status_code, 302)
        self.assertEqual(self.client.get(f"{self.admin}origine-des-demandes/").status_code, 302)

    def test_enrollment_then_backup_code(self):
        from django_otp.plugins.otp_totp.models import TOTPDevice

        r = self.client.get(self.url)
        self.assertContains(r, "<svg")  # QR code
        device = TOTPDevice.objects.get(user=self.user)
        self.assertFalse(device.confirmed)
        r = self.client.post(self.url, {"code": "000000"})
        self.assertContains(r, "Code incorrect")
        device.refresh_from_db()
        self.assertGreater(device.throttling_failure_count, 0)  # anti-essais en série de django-otp
        device.throttle_reset()
        r = self.client.post(self.url, {"code": self.current_code(device)})
        self.assertContains(r, "Vos codes de secours")
        codes = re.findall(r"<code>(\d{8})</code>", r.content.decode())
        self.assertEqual(len(codes), 10)
        self.assertEqual(self.client.get(self.admin).status_code, 200)

        # Nouvelle session : vérification demandée ; un code de secours marche une seule fois.
        self.client.logout()
        self.client.force_login(self.user)
        self.assertContains(self.client.get(self.url), "Code de vérification")
        r = self.client.post(self.url, {"code": codes[0], "next": self.admin})
        self.assertRedirects(r, self.admin, fetch_redirect_response=False)
        self.client.logout()
        self.client.force_login(self.user)
        r = self.client.post(self.url, {"code": codes[0]})
        self.assertContains(r, "Code incorrect")

    def test_next_parameter_cannot_redirect_elsewhere(self):
        from django_otp.plugins.otp_totp.models import TOTPDevice

        self.client.get(self.url)
        device = TOTPDevice.objects.get(user=self.user)
        r = self.client.post(self.url, {"code": self.current_code(device), "next": "https://pirate.example/"})
        self.assertNotContains(r, "pirate.example")

    def test_reset_command(self):
        from django_otp.plugins.otp_totp.models import TOTPDevice

        self.client.get(self.url)
        call_command("reset_2fa", "chef", stdout=io.StringIO())
        self.assertFalse(TOTPDevice.objects.filter(user=self.user).exists())

    def test_public_site_unaffected(self):
        self.assertEqual(self.client.get("/fr/").status_code, 200)


@override_settings(PREVIEW_PASSWORD="motdepasse-preprod")
class PreviewTests(Base):
    def auth(self, user, pwd):
        import base64

        return {"HTTP_AUTHORIZATION": "Basic " + base64.b64encode(f"{user}:{pwd}".encode()).decode()}

    def test_site_is_locked_and_not_indexed(self):
        r = self.client.get("/fr/")
        self.assertEqual(r.status_code, 401)
        self.assertIn("Basic", r["WWW-Authenticate"])
        self.assertEqual(self.client.get("/fr/", **self.auth("smartmove", "faux")).status_code, 401)
        r = self.client.get("/fr/", **self.auth("smartmove", "motdepasse-preprod"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["X-Robots-Tag"], "noindex, nofollow")
        robots = self.client.get("/robots.txt").content.decode()
        self.assertIn("Disallow: /\n", robots)


class FilePermissionTests(Base):
    def test_private_documents_are_owner_only(self):
        import stat

        upload = SimpleUploadedFile("permis.png", png_bytes(), content_type="image/png")
        self.client.post("/fr/devenir-chauffeur/", FormTests.driver_data(self, doc_license=upload))
        path = Path(PrivateDocument.objects.get().file.path)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)


class DomainAndAppLinkTests(Base):
    """Domaine officiel unique et boutons vers l'application (app.smartmovecongo.com)."""

    APP = "https://app.smartmovecongo.com"

    @override_settings(CANONICAL_HOST="smartmovecongo.com", ALLOWED_HOSTS=["smartmovecongo.com", "www.smartmovecongo.com"])
    def test_www_redirects_to_official_address(self):
        r = self.client.get("/fr/contact/?x=1", HTTP_HOST="www.smartmovecongo.com")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "https://smartmovecongo.com/fr/contact/?x=1")
        self.assertEqual(self.client.get("/fr/", HTTP_HOST="smartmovecongo.com").status_code, 200)
        self.assertEqual(self.client.get("/fr/", HTTP_HOST="pirate.example").status_code, 400)

    def open_app(self):
        from vitrine.models import SiteSettings

        s = SiteSettings.load()
        s.web_app_url, s.app_status = self.APP, SiteSettings.APP_AVAILABLE
        s.full_clean()
        s.save()

    def test_buttons_lead_to_waitlist_until_app_is_open(self):
        body = self.client.get("/fr/").content.decode()
        self.assertNotIn(self.APP, body)
        self.assertIn("Rejoindre la liste d&#x27;attente", body)
        self.open_app()
        body = self.client.get("/fr/").content.decode()
        self.assertIn(f'href="{self.APP}"', body)
        self.assertIn("Ouvrir l&#x27;application", body)
        self.assertNotIn("Être informé du lancement", body)
        app_page = self.client.get("/fr/application/").content.decode()
        self.assertIn("Sur l&#x27;écran d&#x27;accueil", app_page)
        self.assertNotIn('name="form" value="waitlist"', app_page)
        self.assertIn(self.APP, self.client.get("/en/vehicle-owners/").content.decode())

    def test_test_or_insecure_app_address_is_refused(self):
        from django.core.exceptions import ValidationError

        from vitrine.models import SiteSettings

        s = SiteSettings.load()
        for bad in ("https://test.smartmovecongo.com", "http://app.smartmovecongo.com"):
            s.web_app_url = bad
            with self.assertRaises(ValidationError):
                s.full_clean()
        s.web_app_url, s.app_status = "", SiteSettings.APP_AVAILABLE
        with self.assertRaises(ValidationError):
            s.full_clean()


class ContentUpdateTests(Base):
    """Les textes mis à jour dans le dépôt s'appliquent, sauf ceux modifiés par l'équipe."""

    def test_repo_updates_apply_only_to_untouched_texts(self):
        import json as _json
        from unittest import mock

        untouched, edited = Text.objects.get(key="nav.help"), Text.objects.get(key="nav.news")
        edited.fr = "Nos nouvelles"
        edited.save()
        content = _json.loads((Path(settings.BASE_DIR) / "content" / "texts.json").read_text(encoding="utf-8"))
        content["nav.help"]["fr"] = "Aide (nouvelle version)"
        content["nav.news"]["fr"] = "Actualités (nouvelle version)"
        real_read = Path.read_text

        def fake_read(self, *a, **k):
            return _json.dumps(content) if self.name == "texts.json" else real_read(self, *a, **k)

        with mock.patch.object(Path, "read_text", fake_read):
            call_command("load_site_content", stdout=io.StringIO())
        untouched.refresh_from_db()
        edited.refresh_from_db()
        self.assertEqual(untouched.fr, "Aide (nouvelle version)")
        self.assertEqual(edited.fr, "Nos nouvelles")

    def test_deleted_faq_question_is_not_recreated(self):
        from vitrine.models import FAQItem

        FAQItem.objects.filter(question_fr__startswith="Comment payer").delete()
        call_command("load_site_content", stdout=io.StringIO())
        self.assertFalse(FAQItem.objects.filter(question_fr__startswith="Comment payer").exists())


class SeoTests(Base):
    """Référencement : identité structurée, FAQ, offres d'emploi, vérification des moteurs."""

    def jsonld(self, path):
        body = self.client.get(path).content.decode()
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S)
        self.assertEqual(len(blocks), 1, path)
        return json.loads(blocks[0])["@graph"], body

    def test_organization_identity_on_every_page(self):
        for lang in LANGUAGES:
            for route in ROUTES:
                graph, _ = self.jsonld(path_for(route, lang))
                org = next(n for n in graph if n["@type"] == "Organization")
                self.assertEqual(org["name"], "SMART MOVE")
                self.assertIn("SmartMove", org["alternateName"])
                self.assertEqual(org["address"]["addressCountry"], "CD")

    def test_faq_and_breadcrumb(self):
        graph, _ = self.jsonld("/fr/aide/")
        faq = next(n for n in graph if n["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 10)
        crumbs = next(n for n in graph if n["@type"] == "BreadcrumbList")
        self.assertEqual(crumbs["itemListElement"][-1]["name"], "Aide et FAQ")

    def test_job_posting_for_google_jobs(self):
        from vitrine.models import JobOffer

        JobOffer.objects.create(slug="chef-operations", title_fr="Chef des opérations", description_fr="Mission",
                                contract="cdi", is_published=True)
        graph, _ = self.jsonld("/fr/carrieres/chef-operations/")
        job = next(n for n in graph if n["@type"] == "JobPosting")
        self.assertEqual(job["employmentType"], "FULL_TIME")
        self.assertEqual(job["jobLocation"]["address"]["addressCountry"], "CD")

    def test_structured_data_cannot_break_out_of_script(self):
        Article.objects.create(slug="x", title_fr="</script><script>alert(1)</script>", summary_fr="s", body_fr="b", is_published=True)
        _, body = self.jsonld("/fr/actualites/x/")
        self.assertNotIn("<script>alert(1)", body)

    def test_search_engine_verification_tags(self):
        from vitrine.models import SiteSettings

        s = SiteSettings.load()
        s.google_site_verification, s.bing_site_verification = "abc123", "B1N6"
        s.save()
        body = self.client.get("/fr/").content.decode()
        self.assertIn('<meta name="google-site-verification" content="abc123">', body)
        self.assertIn('<meta name="msvalidate.01" content="B1N6">', body)


class HardeningTests(Base):
    def test_security_txt(self):
        r = self.client.get("/.well-known/security.txt")
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn("Contact: ", body)
        self.assertIn("Expires: ", body)

    def test_extra_security_headers(self):
        r = self.client.get("/fr/")
        self.assertEqual(r["Cross-Origin-Resource-Policy"], "same-origin")
        self.assertEqual(r["X-Permitted-Cross-Domain-Policies"], "none")

    @override_settings(ADMIN_ALLOWED_IPS=["10.0.0.0/8"])
    def test_admin_hidden_outside_allowed_ips(self):
        admin = f"/{settings.ADMIN_PATH}login/"
        self.assertEqual(self.client.get(admin, REMOTE_ADDR="203.0.113.9").status_code, 404)
        self.assertEqual(self.client.get(admin, REMOTE_ADDR="10.1.2.3").status_code, 200)
        self.assertEqual(self.client.get("/fr/", REMOTE_ADDR="203.0.113.9").status_code, 200)


class SeedSyncCommandTests(Base):
    """Mise à jour sur un serveur déjà installé : contenus de départ intacts mis à jour, retouches préservées."""

    def test_legal_pages_sync_respects_edits_and_validation(self):
        from vitrine.models import LegalPage

        baseline = json.loads((Path(settings.BASE_DIR) / "vitrine/management/commands/legal_seed_baseline.json").read_text(encoding="utf-8"))
        for key, values in baseline.items():
            LegalPage.objects.filter(key=key).update(**values)   # serveur installé avec le contenu d'origine
        LegalPage.objects.filter(key="privacy").update(body_fr="Texte retouché par l'équipe")
        LegalPage.objects.filter(key="terms").update(legal_validated=True)
        call_command("sync_seeded_legal_pages", stdout=io.StringIO())   # aperçu : rien ne change
        self.assertIn("À COMPLÉTER", LegalPage.objects.get(key="mentions").body_fr)
        call_command("sync_seeded_legal_pages", "--apply", stdout=io.StringIO())
        self.assertNotIn("À COMPLÉTER", LegalPage.objects.get(key="mentions").body_fr)
        self.assertEqual(LegalPage.objects.get(key="privacy").body_fr, "Texte retouché par l'équipe")
        self.assertIn("À COMPLÉTER", LegalPage.objects.get(key="terms").body_fr)
        for page in LegalPage.objects.all():
            self.assertNotIn("\\n", page.body_fr)

    def test_faq_sync_respects_edits(self):
        from vitrine.models import FAQItem

        baseline = json.loads((Path(settings.BASE_DIR) / "vitrine/management/commands/faq_seed_baseline.json").read_text(encoding="utf-8"))
        for question, values in baseline.items():
            FAQItem.objects.filter(question_fr=question).update(**values)
        edited = "Comment le prix est-il fixé ?"
        FAQItem.objects.filter(question_fr=edited).update(answer_ln="Réponse de l'équipe")
        call_command("sync_seeded_faq", "--apply", stdout=io.StringIO())
        seed = {x["question_fr"]: x for x in json.loads((Path(settings.BASE_DIR) / "content/seed.json").read_text(encoding="utf-8"))["faq"]}
        first = "Qu'est-ce que SMART MOVE ?"
        self.assertEqual(FAQItem.objects.get(question_fr=first).answer_ln, seed[first]["answer_ln"])
        self.assertEqual(FAQItem.objects.get(question_fr=edited).answer_ln, "Réponse de l'équipe")

    def test_public_settings_command(self):
        from vitrine.models import SiteSettings

        call_command("configure_public_site_settings", stdout=io.StringIO())
        s = SiteSettings.load()
        s.full_clean()
        self.assertEqual(s.instagram_url, "https://www.instagram.com/smartmove.sm/")
        self.assertTrue(s.opening_hours_en)
        body = self.client.get("/en/contact/").content.decode()
        self.assertIn("Monday–Saturday", body)
        self.assertIn("https://wa.me/243816873691", body)
