# 01 — Cahier des charges du site web SMART MOVE

| Champ | Valeur |
|---|---|
| Version | 1.0 (proposition) |
| Date | 24 novembre 2026 |
| Statut | **À VALIDER** par le fondateur |
| Périmètre | Site institutionnel et commercial. Indépendant de la plateforme opérationnelle |

## 1. Positionnement

SMART MOVE est une **entreprise technologique congolaise de mobilité** à ambition internationale. Signature : **MOBILITY MADE SMART**. Kinshasa est le **premier marché**. Le site ne prétend à aucune présence internationale.

Les tricycles sont le **premier moyen de développement opérationnel**. Ils ne définissent pas l'entreprise. Le site présente un écosystème multimodal (tricycles, motos, voitures, utilitaires, minibus, camions) **ouvert progressivement**.

Deux piliers d'importance égale, présentés comme complémentaires :

| Pilier | Définition publique |
|---|---|
| **SMART MOVE FLEET** | Exploitation et gestion de la flotte propre de SMART MOVE (véhicules SMART MOVE, chauffeurs recrutés et accompagnés par SMART MOVE) |
| **SMART MOVE MARKETPLACE** | Plateforme de mise en relation entre les clients et des prestataires indépendants disposant de véhicules **avec chauffeur** |

## 2. Objectifs

| # | Objectif | Moyen sur le site | Indicateur proposé |
|---|---|---|---|
| O1 | Vitrine institutionnelle officielle | Accueil, À propos, Actualités, pages légales | Visites, temps de lecture |
| O2 | Acquisition de clients | Services, Tarifs et zones, liste d'attente de l'application | Inscriptions à la liste d'attente |
| O3 | Recrutement de chauffeurs | Page et formulaire « Devenir chauffeur partenaire » | Candidatures reçues et retenues |
| O4 | Recrutement de propriétaires partenaires | Page et formulaire « Propriétaires de véhicules » | Demandes reçues et partenaires activés |
| O5 | Point d'entrée entreprises | Page et formulaire « Solutions pour entreprises » | Demandes qualifiées |
| O6 | Pédagogie | Comment ça marche, Sécurité et confiance, FAQ | Baisse des questions répétitives |
| O7 | Accès à l'application | Page « Application » : liste d'attente, puis liens de téléchargement (interrupteur dans l'administration) | Clics vers l'application |

## 3. Hors périmètre de la V1 (exigence du fondateur)

Pas de réservation ni de gestion des courses. Pas de GPS opérationnel, de portefeuille, de paiement, ni de tableau de bord client ou partenaire. Pas de compte public sur le site. Le site **n'appelle pas** la plateforme opérationnelle et ne partage avec elle ni base de données, ni comptes, ni secrets.

## 4. Pages (les 17 pages demandées sont toutes présentes)

Voir [03_ARBORESCENCE_PARCOURS.md](03_ARBORESCENCE_PARCOURS.md). Regroupements proposés : uniquement dans le **menu** (Solutions / Nous rejoindre / SMART MOVE). Aucune page n'est supprimée.

## 5. Exigences fonctionnelles

| Réf. | Exigence | État |
|---|---|---|
| F-01 | 17 pages publiques en français, anglais et lingala, adresses distinctes par langue (`/fr/`, `/en/`, `/ln/`) | Fait |
| F-02 | Sélecteur de langue sur chaque page, qui conserve la page courante ; mémorisation du choix | Fait |
| F-03 | Tous les textes administrables, y compris menus, boutons, libellés et messages d'erreur des formulaires | Fait |
| F-04 | Traduction manquante : affichage en français et bandeau « non encore traduit » | Fait |
| F-05 | Indicateur « à relire » par langue et par texte ; export CSV pour les relecteurs et import du fichier relu | Fait |
| F-06 | Six formulaires : chauffeur, propriétaire, entreprise, contact, candidature professionnelle, liste d'attente | Fait |
| F-07 | Pièces jointes (permis, pièce d'identité, document véhicule, CV) protégées, téléchargeables seulement par les rôles habilités | Fait |
| F-08 | Suivi des demandes : état (Nouveau → Archivé), notes internes, filtres, export CSV | Fait |
| F-09 | Actualités, offres d'emploi, FAQ, zones de couverture et pages légales gérées dans l'administration | Fait |
| F-10 | Interrupteurs : état de l'application (liste d'attente / disponible), affichage de tarifs indicatifs (désactivé) | Fait |
| F-11 | Avis interne par e-mail à chaque nouvelle demande, sans donnée personnelle ni pièce jointe | Fait (SMTP à configurer) |
| F-12 | Plan du site XML multilingue, robots.txt, balises hreflang, canonical, Open Graph | Fait |

## 6. Exigences non fonctionnelles

| Réf. | Exigence | Mesure |
|---|---|---|
| NF-01 | Mobile d'abord, lisible de 320 px à grand écran, sans défilement horizontal | Vérifié par capture automatique (390 px et 1366 px) |
| NF-02 | Léger et rapide sur réseau mobile | Page d'accueil environ 25 Ko de HTML, 1 CSS, 1 JS de 1 Ko, polices de 17 Ko. Aucune ressource externe |
| NF-03 | Sécurité (voir [02 §5](02_ARCHITECTURE_TECHNIQUE.md#5-sécurité)) | Tests automatisés |
| NF-04 | Accessibilité : contrastes de la charte, navigation au clavier, lien d'évitement, libellés de formulaires | Contrastes de la charte respectés, dont jamais de blanc sur vert |
| NF-05 | Maintenable par une petite équipe : une dépendance principale, aucun outil de compilation | Voir 02 |
| NF-06 | Hébergement économique | Un petit serveur virtuel suffit (voir 02 §6) |

## 7. Règles de communication (appliquées et testées)

1. SMART MOVE est présentée comme une **entreprise de solutions de mobilité**, jamais comme « une entreprise de tricycles ».
2. Aucune promesse non vérifiée : ni « 24/7 », ni « 100 % », ni « garanti », ni « temps réel », ni « suivi GPS », ni tarifs chiffrés, ni zones non ouvertes. Un **test automatique** refuse ces formulations dans les textes de départ.
3. Aucun mécanisme interne : ni versements journaliers, ni recettes, ni commissions, ni portefeuille. Les conditions financières d'un partenariat sont « communiquées par écrit lors de l'étude du dossier ».
4. Les fonctionnalités prévues sont présentées comme telles (« fonctionnement prévu », « ouvert progressivement »).
5. L'abréviation « SMM » est interdite (règle V1.0). Un test la recherche.
6. Les informations qui dépendent du fondateur sont marquées **[À COMPLÉTER PAR SMART MOVE]** ou listées dans [05_DECISIONS_EN_ATTENTE.md](05_DECISIONS_EN_ATTENTE.md).

## 8. Back-office (volontairement simple)

L'outil d'administration est celui de Django, éprouvé, traduit en français et aux couleurs SMART MOVE. Il a trois rôles en plus du compte fondateur :

| Rôle | Accès |
|---|---|
| Éditeur du site | Textes et traductions, actualités, FAQ, zones, offres d'emploi, pages légales, réglages |
| Recrutement | Candidatures chauffeurs, propriétaires et professionnelles, **documents joints** |
| Commercial | Demandes entreprises, messages de contact, liste d'attente |

Les données envoyées par le public sont **en lecture seule**. L'équipe gère l'état et les notes internes.
