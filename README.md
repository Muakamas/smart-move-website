# Site web SMART MOVE

Site institutionnel et commercial de SMART MOVE — **MOBILITY MADE SMART**.

> **Dépôt indépendant** de la plateforme opérationnelle SMART MOVE : aucun code, aucune base, aucun compte ni secret partagé. Le site peut être hébergé n'importe où, séparément de l'application. Son historique de création est conservé (il a été extrait du dépôt de la plateforme le 27/11/2026).

**Pile** : Django 5.2 LTS · SQLite · gabarits HTML rendus côté serveur · CSS et JavaScript natifs, sans compilation · trois langues (FR, EN, LN) administrables.

## Démarrer

Guide pas à pas : [docs/08_TESTER_EN_LOCAL.md](docs/08_TESTER_EN_LOCAL.md). En bref :

```bash
./scripts/demarrer.sh --demo        # macOS / Linux
.\scripts\demarrer.ps1 -Demo         # Windows PowerShell
```

Le script installe ce qu'il faut, prépare la base, demande la création du compte administrateur, puis lance le site : http://127.0.0.1:8000 (administration : `/gestion/`). L'option démo ajoute des données fictives marquées [DÉMO].

Tests : `python manage.py test tests` (54 tests), lancés automatiquement par GitHub à chaque modification (`.github/workflows/ci.yml`).

## Documentation

| Document | Contenu |
|---|---|
| [docs/01_CAHIER_DES_CHARGES.md](docs/01_CAHIER_DES_CHARGES.md) | Cahier des charges, objectifs, exigences, règles de communication |
| [docs/02_ARCHITECTURE_TECHNIQUE.md](docs/02_ARCHITECTURE_TECHNIQUE.md) | Choix techniques justifiés, multilingue, sécurité, hébergement |
| [docs/03_ARBORESCENCE_PARCOURS.md](docs/03_ARBORESCENCE_PARCOURS.md) | Arborescence, menu, parcours, fonctionnalités de l'administration |
| [docs/04_DIRECTION_ARTISTIQUE.md](docs/04_DIRECTION_ARTISTIQUE.md) | Direction artistique ; captures dans [docs/maquettes/](docs/maquettes/) |
| [docs/05_DECISIONS_EN_ATTENTE.md](docs/05_DECISIONS_EN_ATTENTE.md) | Décisions qui attendent le fondateur |
| [docs/06_EXPLOITATION.md](docs/06_EXPLOITATION.md) | Installation, mise en ligne, sauvegardes, guide de l'équipe |
| [docs/07_RESEAUX_SOCIAUX.md](docs/07_RESEAUX_SOCIAUX.md) | Guide des réseaux sociaux : comptes, rôles, ligne éditoriale, liens suivis, réponses types, crise |
| [docs/08_TESTER_EN_LOCAL.md](docs/08_TESTER_EN_LOCAL.md) | Installer et tester le site sur votre ordinateur, parcours de test |
| [docs/09_MISE_EN_LIGNE.md](docs/09_MISE_EN_LIGNE.md) | Mettre le site en ligne sur un VPS : préproduction, domaine, ouverture au public |
| [docs/10_REFERENCEMENT.md](docs/10_REFERENCEMENT.md) | Référencement Google : Search Console, fiche d'établissement, cohérence, objectifs réalistes |
| [docs/SUIVI.md](docs/SUIVI.md) | Comptes rendus d'étape |
| [docs/CHARTE_GRAPHIQUE.md](docs/CHARTE_GRAPHIQUE.md) | Charte graphique SMART MOVE (copie de référence) |

## Commandes utiles

| Commande | Rôle |
|---|---|
| `load_site_content [--overwrite]` | Charge le contenu de départ sans écraser les modifications de l'équipe |
| `export_site_content` | Exporte les textes de la base vers `content/texts.json` |
| `import_texts fichier.csv` | Importe des traductions relues (format de l'export de l'administration) |
| `texts_status` | Avancement des traductions par langue |
| `setup_roles` | Crée les rôles Éditeur du site, Recrutement et Commercial |
| `load_demo_data [--remove]` | Données de démonstration [DÉMO] (développement uniquement) |
| `reset_2fa IDENTIFIANT` | Réinitialise la double authentification d'un membre (téléphone et codes perdus) |
| `generate_share_images` | Régénère les images de partage des réseaux sociaux (après une modification des titres) |

## Mise en ligne

Site public : **https://smartmovecongo.com** · application : **https://app.smartmovecongo.com**. Scripts serveur dans [deploy/](deploy/) (Ubuntu, serveur partagé avec la plateforme) : `diagnostic-serveur.sh` (lecture seule, à lancer en premier), `installer-serveur.sh`, `mettre-a-jour.sh`, `changer-domaine.sh`, `preproduction.sh on|off`. Guide : [docs/09_MISE_EN_LIGNE.md](docs/09_MISE_EN_LIGNE.md).
