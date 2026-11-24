# 04 — Direction artistique

Source : charte de la plateforme (`docs/BRAND_GUIDELINES.md` à la racine du dépôt) et planche d'identité d'origine. **Aucune identité différente n'est introduite.**

## Intention

*Moderne, technologique, élégante, internationale et crédible.* Des pages claires et aérées, une hiérarchie typographique nette, et un seul appel à l'action principal par bloc. Le décor reprend les **bandes diagonales bleue et verte** de la planche d'identité, en grands aplats très légers.

## Couleurs (variables `:root` de `static/css/site.css`, jamais de couleur en dur)

| Usage | Couleur |
|---|---|
| Principal, liens, boutons, confiance | Bleu `#0073C6` (survol `#005A9C`, fond doux `#E3F0FA`) |
| Mobilité, validation, accent | Vert `#2BB673` (texte vert : `#16724A` ; fond doux `#E2F5EC`) |
| Texte, pied de page | Gris `#333333` (texte secondaire `#5A6068`) |
| Fonds de section | Blanc `#F3F3F3` alterné avec `#FFFFFF` |

Contraste : **jamais de texte blanc sur le vert** (2,6:1). Le bouton vert porte un texte gris foncé (4,8:1), comme dans la charte.

## Typographie

**Poppins**, auto-hébergée (sous-ensemble WOFF2 de 8,5 Ko par graisse, sans service externe). Bold pour les titres, Regular pour le texte. Les titres suivent une échelle fluide (`clamp`) : 32 à 54 px pour le titre principal. Le texte fait au moins 16 px. Le sur-titre en capitales espacées rappelle la signature MOBILITY MADE SMART.

Limite : la police ne contient pas les lettres ɛ et ɔ du lingala standard. Elles s'afficheraient avec la police système. Les textes actuels ne les utilisent pas (orthographe courante à Kinshasa) : voir D-13.

## Logo

Les fichiers d'origine de la plateforme sont utilisés **sans retouche**. En-tête blanc. Dans le pied de page gris, le logo est posé **sur une carte blanche**, comme le prévoit la charte en l'absence de version négative.

## Composants

En-tête fixe et blanc · menu déroulant sur ordinateur, panneau plein écran sur téléphone · cartes blanches à coins de 14 px · cartes « piliers » avec un filet bleu (FLEET) ou vert (MARKETPLACE) · étapes numérotées bleu, vert, gris · pastilles d'état avec mot et couleur · bandeau d'appel bleu · formulaires en cartes avec choix sous forme de pastilles (cible tactile d'au moins 44 px).

## Illustrations

Pas de photographie inventée, pas de banque d'images. Le visuel d'accueil est un **plan de ville stylisé** (trajet, repères) dessiné en SVG aux couleurs de la charte. Les pictogrammes au trait sont **génériques et multimodaux** : tricycle, moto, voiture, utilitaire, minibus, camion. Le site gagnera à intégrer de **vraies photos de l'équipe et des véhicules à Kinshasa** (D-07).

## Maquettes

Les maquettes sont **les pages elles-mêmes**, consultables en local (voir README) et en captures dans le compte rendu d'étape.
