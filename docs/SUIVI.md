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
