# Site web SMART MOVE

Site institutionnel et commercial de SMART MOVE — **MOBILITY MADE SMART**.

> **Chantier indépendant** de la plateforme opérationnelle : aucun fichier de la plateforme n'est modifié, aucun code n'est partagé (ni base, ni comptes, ni secrets). Ce dossier est conçu pour être déplacé tel quel dans son propre dépôt (décision D-01).

**Pile** : Django 5.2 LTS · SQLite · gabarits HTML rendus côté serveur · CSS et JavaScript natifs, sans compilation · trois langues (FR, EN, LN) administrables.

## Démarrer

```bash
cd website
pip install -r requirements.txt
echo SM_DEBUG=1 > .env
python manage.py migrate && python manage.py load_site_content && python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver        # site : http://127.0.0.1:8000  ·  administration : /gestion/
python manage.py test tests       # 32 tests
```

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
| [docs/SUIVI.md](docs/SUIVI.md) | Comptes rendus d'étape |
| [ci/website.yml](ci/website.yml) | Intégration continue proposée (à activer dans le dépôt dédié) |

## Commandes utiles

| Commande | Rôle |
|---|---|
| `load_site_content [--overwrite]` | Charge le contenu de départ sans écraser les modifications de l'équipe |
| `export_site_content` | Exporte les textes de la base vers `content/texts.json` |
| `import_texts fichier.csv` | Importe des traductions relues (format de l'export de l'administration) |
| `texts_status` | Avancement des traductions par langue |
| `setup_roles` | Crée les rôles Éditeur du site, Recrutement et Commercial |
| `generate_share_images` | Régénère les images de partage des réseaux sociaux (après une modification des titres) |
