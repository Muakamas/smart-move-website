# 03 — Arborescence, parcours utilisateurs et fonctionnalités

## 1. Arborescence (17 pages demandées, toutes présentes)

| # | Page demandée | Adresse FR | Adresse EN | Menu | Formulaire |
|---|---|---|---|---|---|
| 1 | Accueil | `/fr/` | `/en/` | Logo | — |
| 2 | À propos | `/fr/a-propos/` | `/en/about/` | SMART MOVE | — |
| 3 | Nos services | `/fr/services/` | `/en/services/` | Solutions | — |
| 4 | SMART MOVE FLEET | `/fr/smart-move-fleet/` | `/en/smart-move-fleet/` | Solutions | — |
| 5 | SMART MOVE MARKETPLACE | `/fr/smart-move-marketplace/` | `/en/smart-move-marketplace/` | Solutions | — |
| 6 | Comment ça marche | `/fr/comment-ca-marche/` | `/en/how-it-works/` | Premier niveau | — |
| 7 | Sécurité et confiance | `/fr/securite-et-confiance/` | `/en/safety-and-trust/` | Premier niveau | — |
| 8 | Devenir chauffeur partenaire | `/fr/devenir-chauffeur/` | `/en/become-a-driver/` | Nous rejoindre | Candidature chauffeur et documents |
| 9 | Propriétaire de véhicule | `/fr/proprietaires-de-vehicules/` | `/en/vehicle-owners/` | Nous rejoindre | Candidature propriétaire et document |
| 10 | Solutions pour entreprises | `/fr/entreprises/` | `/en/business/` | Solutions | Demande entreprise |
| 11 | Tarifs et zones | `/fr/tarifs-et-zones/` | `/en/pricing-and-coverage/` | Solutions | — |
| 12 | Aide et FAQ | `/fr/aide/` | `/en/help/` | SMART MOVE | — |
| 13 | Actualités (liste et article) | `/fr/actualites/…` | `/en/news/…` | SMART MOVE | — |
| 14 | Carrières (liste et offre) | `/fr/carrieres/…` | `/en/careers/…` | Nous rejoindre | Candidature (spontanée ou à une offre) et CV |
| 15 | Contact | `/fr/contact/` | `/en/contact/` | SMART MOVE | Message |
| 16 | Application / liste d'attente | `/fr/application/` | `/en/app/` | Bouton « Obtenir l'application » | Liste d'attente |
| 17 | Pages légales (4) | `/fr/legal/{mentions,privacy,cookies,terms}/` | idem | Pied de page | — |

Lingala : `/ln/` avec les mêmes adresses que le français, en attendant la décision D-12.

## 2. Regroupements proposés (menu uniquement)

Cinq entrées au lieu de dix-sept, pour un menu lisible sur téléphone :

- **Solutions** : Nos services · FLEET · MARKETPLACE · Entreprises · Tarifs et zones
- **Comment ça marche** (une page avec quatre parcours : clients, chauffeurs, propriétaires, entreprises)
- **Sécurité**
- **Nous rejoindre** : Chauffeurs · Propriétaires · Carrières
- **SMART MOVE** : À propos · Actualités · Aide · Contact
- Bouton permanent **« Obtenir l'application »**, qui devient automatiquement « Télécharger » quand l'application est publiée

Le pied de page reprend toutes les pages et les quatre pages légales.

## 3. Parcours prioritaires

| Profil | Entrée typique | Parcours | Conversion |
|---|---|---|---|
| Client particulier | Accueil (réseaux sociaux, bouche-à-oreille) | Accueil → Services → Tarifs et zones → Application | Inscription à la liste d'attente |
| Chauffeur | Annonce, recommandation | Accueil (carte « Chauffeurs ») → Devenir chauffeur → formulaire | Candidature |
| Propriétaire | Recommandation, page MARKETPLACE | MARKETPLACE → Propriétaires → formulaire | Demande de partenariat |
| Entreprise | Recherche, LinkedIn | Accueil → Solutions entreprises → formulaire | Demande qualifiée |
| Candidat salarié | LinkedIn, réseaux sociaux | Carrières → offre → formulaire et CV | Candidature |
| Journaliste, partenaire institutionnel | Recherche | À propos → Actualités → Contact | Message |

Chaque formulaire : une colonne sur téléphone, champs facultatifs signalés, erreurs en clair, confirmation explicite. La page renvoie l'adresse `?envoye=1`, ce qui évite un double envoi si le visiteur actualise.

## 4. Fonctionnalités par écran de l'administration

| Écran | Ce que l'équipe peut faire |
|---|---|
| Textes du site (traductions) | Modifier chaque texte dans les trois langues ; filtrer par page, par traduction manquante, par « à relire » ; valider en lot ; exporter en CSV |
| Actualités | Rédiger (FR obligatoire, EN et LN facultatifs), illustrer, publier ou dépublier, programmer une date |
| Offres d'emploi | Publier avec une date limite. Une offre expirée disparaît automatiquement |
| FAQ, zones, pages légales | Modifier, ordonner, publier. État des zones : disponible, lancement progressif, à l'étude. Case « validé par un juriste » |
| Réglages du site | Coordonnées, réseaux sociaux, état de l'application, liens vers les boutiques, e-mails à prévenir |
| Origine des demandes et liens suivis | Demandes reçues et retenues par source, campagne et réponse déclarée ; créer un lien suivi à publier sur un réseau social |
| Demandes (6 types) | Lister, filtrer, rechercher, changer l'état, annoter, télécharger les documents (selon le rôle), exporter en CSV |
