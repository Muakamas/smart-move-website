# 02 — Architecture technique et justification des choix

| Champ | Valeur |
|---|---|
| Version | 1.0 |
| Date | 24 novembre 2026 |
| Statut | Proposition de Claude, **à examiner par Ben** (choix technique réversible) |

## 1. Décision

**Django 5.2 LTS + SQLite + pages rendues côté serveur (gabarits HTML), sans framework JavaScript ni étape de compilation.** Le back-office est l'administration intégrée de Django.

```
Visiteur ──HTTPS──> Caddy ou Nginx (certificat, fichiers statiques)
                        │
                        └──> Gunicorn ──> Django (site + administration)
                                              ├── SQLite : textes, contenus, demandes
                                              ├── data/media/   : images publiques (actualités)
                                              └── data/private/ : documents des candidats (jamais servis directement)
```

## 2. Pourquoi ce choix (et pas un autre)

Besoins déterminants : (a) un **back-office sûr** avec comptes, droits et traçabilité ; (b) des **formulaires avec pièces jointes protégées** ; (c) un **multilingue administrable** ; (d) une **petite équipe** qui connaît déjà Python (la plateforme principale est en Python/Flask).

| Option | Pour | Contre | Verdict |
|---|---|---|---|
| **Django + SQLite** (retenu) | Administration complète fournie (comptes, droits, journal des modifications, protection CSRF, hachage des mots de passe), bon niveau de sécurité par défaut, Python connu de l'équipe, version LTS maintenue jusqu'en avril 2028, une seule dépendance principale | Rendu serveur : une interface très dynamique demanderait plus de travail (non requis ici) | **Retenu** |
| Flask (comme la plateforme) | Même pile que la plateforme | Il faudrait écrire soi-même l'administration, les droits, l'authentification et les formulaires sécurisés : beaucoup de code sensible à maintenir | Écarté |
| WordPress + extensions | Très répandu, beaucoup de thèmes | Mises à jour de sécurité permanentes (cœur et extensions), extensions multilingues et formulaires payantes ou fragiles, PHP inconnu de l'équipe, documents de candidats difficiles à protéger proprement | Écarté |
| Générateur statique (Astro, Hugo) + CMS sans serveur | Très rapide, hébergement presque gratuit | Les formulaires avec documents privés et le suivi des candidatures exigent quand même un serveur ou des services tiers payants, qui stockeraient des données personnelles hors de notre contrôle | Écarté pour la V1 |
| Next.js / React | Populaire | Chaîne de compilation, deux langages, hébergement plus coûteux, sans bénéfice pour un site de contenu | Écarté |

**SQLite** : le site reçoit surtout des lectures et quelques dizaines de demandes par jour. SQLite (mode WAL) le supporte largement, et la sauvegarde se résume à copier un fichier. Passer à PostgreSQL plus tard ne change pas le code : on change une ligne de réglage, puis `migrate`.

## 3. Conséquences sur la maintenance

- **Dépendances** : Django, Pillow (nettoyage des images) et Gunicorn. Mise à jour : `pip install -U -r requirements.txt`, puis les tests. Django 5.2 reçoit des correctifs de sécurité jusqu'en **avril 2028**. La migration vers la LTS suivante (6.2) est à planifier en 2027.
- **Aucune étape de compilation** : CSS et JavaScript sont écrits directement. Modifier une couleur, c'est modifier une variable dans `static/css/site.css`.
- **Contenu ≠ code** : les textes, actualités, FAQ, zones et offres se modifient dans l'administration, sans développeur.
- **Indépendance** : aucun import ni appel vers la plateforme. Le dossier `website/` peut être déplacé tel quel dans son propre dépôt (`git subtree split --prefix=website`).

## 4. Organisation du code

| Dossier | Rôle |
|---|---|
| `config/` | Réglages (tout ce qui est sensible vient de variables `SM_*`), adresses |
| `vitrine/` | Contenus administrables, langues, pages, balises de gabarit, sécurité commune |
| `candidatures/` | Formulaires publics, anti-abus, demandes reçues, documents privés |
| `templates/` | Gabarits HTML (une page = un fichier) |
| `static/` | CSS, JS, police Poppins (sous-ensemble WOFF2), logo, pictogrammes |
| `content/` | Contenu de départ (`texts.json` : 599 textes × 3 langues, `seed.json` : FAQ, zones, pages légales) |
| `tests/` | Tests automatisés |

### Architecture multilingue

- **Une langue = une adresse** (`/fr/a-propos/`, `/en/about/`, `/ln/a-propos/`), déclarée dans un seul fichier : `vitrine/i18n.py`.
- **Textes d'interface et de pages** : table `Text` (clé stable, `fr`, `en`, `ln`, indicateurs « à relire », note de contexte). Les gabarits n'affichent jamais un texte en dur : `{% t "home.hero.lead" %}`. Le cache est vidé automatiquement à chaque modification.
- **Contenus éditoriaux** (actualités, FAQ, offres, pages légales, zones) : un champ par langue.
- **Repli** : un texte absent s'affiche en français et la page affiche un bandeau qui le signale. Rien n'est jamais vide.
- **Ajouter une langue** : une entrée dans `LANGUAGES`, une colonne par modèle (migration), les adresses dans `ROUTES`.
- **Relecture** : export CSV depuis l'administration, puis `python manage.py import_texts fichier.csv`, puis `texts_status` pour suivre l'avancement.

## 5. Sécurité

| Risque | Mesure | Vérifié par test |
|---|---|---|
| Robots et spam | Champ piège invisible, jeton horodaté signé (envoi trop rapide ou trop ancien rejeté en silence), 5 envois par heure et par connexion, protection CSRF | Oui |
| Fichier malveillant | Extensions PDF/JPG/PNG uniquement, **signature réelle du fichier vérifiée**, 5 Mo maximum. Images **ré-encodées** : métadonnées et position GPS supprimées, contenu caché éliminé | Oui |
| Fuite de documents | Stockés hors du dossier public sous un nom aléatoire, **sans adresse web possible**. Téléchargement uniquement depuis l'administration, par un rôle habilité, en pièce jointe, sans cache | Oui |
| Injection de script | Échappement systématique. Les textes longs n'acceptent qu'une mise en forme minimale, jamais de HTML. Politique CSP stricte : aucun script ni style en ligne sur le site public | Oui |
| Attaque du mot de passe administrateur | Adresse d'administration non publique (`SM_ADMIN_PATH`), 10 échecs puis blocage pendant 15 minutes, mots de passe de 12 caractères minimum | Oui |
| Clickjacking, détournement de contexte | `X-Frame-Options: DENY`, `frame-ancestors 'none'`, Permissions-Policy (géolocalisation, caméra et micro coupés) | Oui |
| Données personnelles | Adresse IP jamais conservée en clair (empreinte salée). Avis internes sans donnée personnelle. Export CSV sans empreinte | — |
| Transport | HTTPS obligatoire en production (HSTS, cookies sécurisés) | Configuration |

Recommandé avant la mise en ligne : double authentification pour les comptes administrateurs (`django-otp`, voir D-17) et sauvegardes chiffrées hors serveur.

## 6. Hébergement proposé (décision D-15)

| Option | Coût indicatif | Commentaire |
|---|---|---|
| **Petit serveur virtuel** (1 vCPU, 1–2 Go de RAM) chez un hébergeur européen, avec Caddy, Gunicorn et une sauvegarde quotidienne | Environ 5 à 10 USD par mois | **Recommandé** : simple, maîtrisé, suffisant pour plusieurs années de trafic d'un site vitrine |
| Plateforme gérée (PaaS) avec disque persistant | Environ 7 à 25 USD par mois | Moins d'administration système, mais disque persistant obligatoire (SQLite et documents) |
| Hébergement mutualisé PHP | — | Incompatible |

Ces prix sont indicatifs (fin 2026) et doivent être vérifiés au moment du choix. Le nom de domaine et la messagerie professionnelle sont à prévoir à part. Procédures détaillées : [06_EXPLOITATION.md](06_EXPLOITATION.md).

## 7. Évolutions prévues sans refonte

- Liens vers l'application dès sa publication : interrupteur déjà présent dans « Réglages du site ».
- Tarifs indicatifs : interrupteur prévu, désactivé. Page à compléter après validation des tarifs.
- Mesure d'audience respectueuse de la vie privée (D-14), captcha Cloudflare Turnstile si le spam augmente, PostgreSQL si la charge l'exige.
