# Suivi du chantier — site web SMART MOVE

## Étape 1 — 24 novembre 2026 : cadrage, architecture et première version fonctionnelle

### Réalisé
- Cahier des charges, architecture justifiée, arborescence et parcours, direction artistique, liste des décisions en attente, guide d'exploitation (`docs/01` à `06`).
- Projet Django indépendant dans `website/` : les **17 pages** sont présentes dans **3 langues**, avec 599 textes administrables. Le lingala et l'anglais sont complets mais **marqués « à relire »**.
- Six formulaires avec anti-spam, pièces jointes protégées et suivi dans l'administration ; trois rôles.
- Actualités, offres d'emploi, FAQ (12 questions), zones (Kinshasa, « Lancement progressif ») et 4 pages légales **provisoires**.
- 24 tests automatisés : pages, langues, formulaires, documents privés, droits, en-têtes de sécurité, et garde-fou contre les promesses non vérifiées. Contrôle visuel automatique sur téléphone (390 px) et ordinateur (1366 px), sans débordement ni erreur.

### Ce qui fonctionne
Navigation complète en FR, EN et LN · changement de langue sur la même page · envoi et suivi des demandes · téléchargement des documents réservé au rôle Recrutement · modification des textes visible immédiatement · plan du site multilingue.

### Reste à faire
1. Décisions de [05_DECISIONS_EN_ATTENTE.md](05_DECISIONS_EN_ATTENTE.md), en priorité D-01 à D-06.
2. Relecture du lingala et de l'anglais par des locuteurs (D-13).
3. Photos réelles (D-07) ; un logo vectoriel est souhaité (le PNG actuel pèse 43 Ko).
4. Double authentification pour l'administration (D-17), hébergement et nom de domaine (D-05, D-15), puis mise en ligne de préproduction.
5. Activer l'intégration continue proposée (`ci/website.yml`) dans le dépôt dédié.
6. Premières actualités et offres d'emploi par l'équipe.

### Risques techniques
- **Le site vit provisoirement dans le dépôt de la plateforme**, dans un dossier séparé. Je n'ai pas pu créer de dépôt dédié. Le risque est faible : aucun fichier existant n'est modifié et l'extraction conserve l'historique. Les tests du site ne tournent pas encore en intégration continue.
- Lingala rédigé par Claude, **non validé** : à relire avant toute communication publique.
- La police Poppins n'a pas les lettres ɛ et ɔ (repli sur la police système si elles sont utilisées).
- Documents de candidats = données sensibles : la durée de conservation (D-03) et la double authentification (D-17) sont à régler **avant** la mise en ligne.

## Étape 2 — 24 novembre 2026 : réseaux sociaux

### Réalisé
- **Guide des réseaux sociaux** ([07_RESEAUX_SOCIAUX.md](07_RESEAUX_SOCIAUX.md)) : plateformes et phases, sécurité des comptes, rôles et validation, ligne éditoriale et interdits, liens suivis, réponses types FR/LN, escalade et crise, outils, calendrier type et rapport mensuel.
- **Origine des demandes** : chaque demande enregistre la source mesurée (lien suivi `utm_*` ou réseau d'où vient la visite, premier contact conservé 30 jours dans un cookie signé sans donnée personnelle) et la réponse facultative « Comment avez-vous connu SMART MOVE ? ».
- **Page d'administration « Origine des demandes »** : demandes reçues et retenues par source et par campagne, avec un générateur de liens suivis. Chaque rôle n'y voit que les demandes qu'il a le droit de consulter.
- **Images de partage** : 9 thèmes × 3 langues, aux couleurs de la charte, avec balises Open Graph et Twitter complètes.
- **WhatsApp** : bouton sur la page Contact et lien dans le pied de page, dès que le numéro est saisi dans les réglages.
- Pages Cookies et Confidentialité de départ complétées (cookie `sm_src`, origine des demandes).
- 32 tests automatisés (8 nouveaux).

### Reste à faire
Décisions RS-01 à RS-09. Création et sécurisation des comptes. Modèles Canva. Calendrier du premier mois.

### Point d'attention
La base locale de développement a été mise à jour. Sur une base déjà en service, les pages Cookies et Confidentialité devraient être mises à jour à la main dans l'administration, car le contenu de départ n'écrase jamais les modifications. Aucune base n'est encore en service.

## Étape 3 — 26 novembre 2026 : préparation de la mise en ligne

### Réalisé
- **Double authentification** obligatoire pour l'administration en production : enrôlement par QR code, 10 codes de secours, protection contre les essais en série, commande `reset_2fa` réservée au serveur. Elle protège aussi les documents des candidats et la page Origine des demandes.
- **Mode préproduction** : tout le site derrière un mot de passe, interdit d'indexation (en-tête `X-Robots-Tag` et `robots.txt`). Il se coupe d'une commande au moment de l'ouverture au public.
- **Kit serveur** (`deploy/`) pour Ubuntu 24.04 : installation complète (pare-feu, mises à jour de sécurité automatiques, utilisateur dédié, Gunicorn, Caddy avec HTTPS automatique, sauvegardes quotidiennes), mise à jour, changement de domaine, préproduction marche/arrêt. Seul le dossier `website` est copié sur le serveur.
- **Démarrage local** : script en une commande, données de démonstration, lecture du fichier `.env` écrit par Windows PowerShell.
- Guides : [08_TESTER_EN_LOCAL.md](08_TESTER_EN_LOCAL.md), [09_MISE_EN_LIGNE.md](09_MISE_EN_LIGNE.md). 40 tests automatisés.

### Vérifié
Configuration de production sous Gunicorn : redirection HTTPS, refus d'un domaine inconnu, préproduction, cookies sécurisés, HSTS, fichiers statiques empreintés, `check --deploy` sans erreur. Double authentification complète testée dans un navigateur.

### Non vérifié
Les scripts serveur n'ont pas été exécutés sur un vrai VPS (pas de serveur ni de Caddy disponibles ici) : seulement relus et contrôlés en syntaxe. Première installation de préférence avec mon appui.

### Décisions
Hébergeur et commande du VPS (D-15). Domaine (D-05). Mentions légales en cours (D-02, D-03) : le site reste en préproduction tant qu'elles ne sont pas finalisées.

## Étape 4 — 27 novembre 2026 : dépôt dédié

### Réalisé
- Le site a son **propre dépôt** (`smart-move-website`), avec tout son historique de création. Il ne dépend plus en rien du dépôt de la plateforme et peut être hébergé ailleurs que l'application.
- Scripts serveur adaptés : clé de déploiement propre au dépôt du site, **migration automatique** d'un serveur installé depuis l'ancien dépôt (rien n'est perdu), domaine conservé lors d'une réinstallation.
- **Intégration continue** active : tests, migrations, ShellCheck sur les scripts serveur, recherche de secrets.
- Charte graphique copiée dans `docs/CHARTE_GRAPHIQUE.md` ; guides 08 et 09 mis à jour.

### Reste à faire
Retirer le dossier `website/` de la branche de travail du dépôt de la plateforme, une fois le nouveau dépôt vérifié par le fondateur.
