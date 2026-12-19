# 05 — Décisions en attente

Le site fonctionne **sans** ces décisions : chaque point est remplacé par un texte prudent ou masqué tant qu'il n'est pas renseigné. Les suggestions de Claude sont des **propositions**, pas des décisions.

## A. Avant la mise en ligne (bloquant)

| # | Décision | Où cela apparaît | Suggestion |
|---|---|---|---|
| D-01 | Dépôt dédié au site | Organisation du code | **Fait** : dépôt `smart-move-website`, historique conservé |
| D-02 | Mentions légales : raison sociale, forme, RCCM, identification nationale, siège, directeur de publication, hébergeur | Pages légales (marquées `[À COMPLÉTER PAR SMART MOVE]`) | À fournir, puis faire valider par le juriste |
| D-03 | Politique de confidentialité : responsable du traitement, **durée de conservation** des candidatures et des documents | Page Confidentialité | Par exemple : 12 mois pour les candidatures non retenues, 3 ans pour les demandes entreprises. À valider par le juriste |
| D-04 | Coordonnées publiques : téléphone, e-mail, WhatsApp, adresse, horaires | Contact, pied de page (masqués tant qu'ils sont vides) | Une adresse `contact@` et un numéro dédié |
| D-05 | Nom de domaine | Configuration | **Fait** : `smartmovecongo.com` (site), `app.smartmovecongo.com` (application) |
| D-06 | Validation des **engagements de confiance** : vérification des partenaires avant activation, entretien des véhicules, prix présenté avant confirmation, coordonnées partagées après confirmation | Sécurité, Comment ça marche, Tarifs | Les confirmer tels quels ou les corriger. Ils découlent des règles V1.0 (DEC-114, DEC-118) |

| D-20 | Phrase publique sur le paiement : « Le paiement se fait directement auprès du chauffeur, à la fin de la course, au prix estimé affiché ; le paiement dans l'application n'est pas encore disponible » (FAQ) | FAQ | Confirmer qu'elle correspond à la pratique réelle (règle Q-056 de la plateforme) |
| D-21 | Adresse de l'application à ouvrir au public : `app.smartmovecongo.com` (l'adresse de test n'est jamais affichée sur le site) | Réglages du site | Activer « Ouverte au public » quand l'application y est en service |
| D-22 | Lien de l'application vers le site (écran de connexion ou « À propos ») et lien direct vers l'écran d'inscription | Plateforme | À prévoir dans la plateforme : aide au référencement et au parcours des nouveaux clients |

## Mise à jour des informations communiquées par le fondateur

### Coordonnées publiques confirmées (à saisir dans « Réglages du site »)
- Téléphone du service client : **+243 816 873 691**
- WhatsApp : **+243 816 873 691**
- E-mail public : **contact@smartmovecongo.com**
- Horaires : **lundi–samedi, 7h–19h**
- Identifiant social communiqué : **smartmove.sm** ; les URL exactes Facebook, Instagram, LinkedIn et TikTok restent à fournir avant saisie.
- Adresse publique : non fournie ; ne pas afficher d'adresse tant qu'elle n'est pas confirmée.

### Autres informations reçues
- Hébergeur communiqué : **Hitech** ; vérifier la dénomination juridique complète et les coordonnées.
- E-mail pour les demandes relatives aux données personnelles : **privacy@smartmovecongo.com** (adresse à créer/tester avant publication).
- Forme juridique : à confirmer. RCCM, Id. Nat., NIF et adresse complète du siège non communiqués.
- Les durées de conservation proposées (12 mois pour candidatures non retenues ; 3 ans pour demandes entreprises/messages) restent à valider par un juriste.
- Responsable du traitement proposé : Direction générale de SMART MOVE ; désignation formelle à confirmer.
- Paiement direct au chauffeur à la fin de la course : confirmé dans le brief du fondateur. Les engagements de vérification des partenaires et de partage des coordonnées restent à confirmer.
- Relecture juridique et relecture du lingala : à confirmer.

## B. Contenu et image

| # | Décision | Suggestion |
|---|---|---|
| D-07 | Photos réelles (équipe, véhicules aux couleurs SMART MOVE, Kinshasa) | Une séance photo. Le site affiche aujourd'hui des illustrations |
| D-08 | État des zones : Kinshasa est affichée « Lancement progressif ». Faut-il lister des communes ? | Lister seulement les communes réellement desservies |
| D-09 | Grille tarifaire publique ou « sur devis » | Garder « prix présenté avant confirmation » jusqu'à la validation des tarifs |
| D-10 | Conditions précises pour les chauffeurs (âge minimum, catégories de permis) et liste des documents pour les propriétaires (lien avec Q-020 de la plateforme) | À fixer avec les opérations et le juriste |
| D-11 | Le site doit-il recueillir la pièce d'identité et le permis dès le formulaire ? Aujourd'hui c'est **facultatif** | Garder facultatif (minimisation des données) et vérifier les originaux en entretien |
| D-12 | Adresses des pages en lingala (aujourd'hui identiques au français) | Les garder : plus simples à partager |
| D-13 | **Relecture du lingala** par des locuteurs de Kinshasa (599 textes, tous marqués « à relire ») et de l'anglais | Export CSV depuis l'administration, relecture d'environ 3 heures à deux, puis import |
| D-14 | Mesure d'audience | Outil sans cookie et respectueux de la vie privée (Plausible, Umami auto-hébergé) |
| D-15 | Hébergement | **Décidé** : le serveur de la plateforme ; installation côte à côte ([09](09_MISE_EN_LIGNE.md)) |
| D-16 | Réseaux sociaux : plateformes, noms, organisation, budget | Voir les décisions RS-01 à RS-09 de [07_RESEAUX_SOCIAUX.md](07_RESEAUX_SOCIAUX.md#12-décisions-du-fondateur) |

## C. Sécurité et exploitation

| # | Décision | Suggestion |
|---|---|---|
| D-17 | Double authentification pour l'administration | **Fait** : obligatoire en production (application d'authentification et codes de secours) |
| D-18 | Personnes ayant accès aux documents des candidats (rôle Recrutement) | Deux personnes au plus |
| D-19 | Destinataires des avis internes par e-mail et fournisseur d'envoi (SMTP) | Une adresse partagée `recrutement@` et une adresse `commercial@` |

## D. Points tranchés par le brief (pour mémoire)

- Signature publique : **MOBILITY MADE SMART**. Cela répond à la question Q-093 de la plateforme pour le site.
- Deux piliers d'importance égale : FLEET et MARKETPLACE.
- Pas de location sans chauffeur (règle DEC-107 de la plateforme), rappelée sur la page Propriétaires.
