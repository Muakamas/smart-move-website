# Charte graphique SMART MOVE — règles d'usage

> Copie de référence de la charte de la plateforme (`docs/BRAND_GUIDELINES.md` du dépôt `smart-move-platform`), pour que le site reste autonome. La planche d'origine est conservée dans le dépôt de la plateforme. Les sections sur `frontend/` et l'application concernent la plateforme ; pour le site, les variables de couleur sont dans `static/css/site.css` et la direction artistique dans [04_DIRECTION_ARTISTIQUE.md](04_DIRECTION_ARTISTIQUE.md).

Référence : la planche d'identité fournie par le fondateur, conservée **telle quelle** dans `assets/brand/original/planche-identite-v1.png`.

## 1. Identité
- **Nom** : Smart Move. **Abréviation** : SM. **Signature** : MOBILITY MADE SMART (majuscules, espacement large, gris).
- Le logo associe les lettres **SM** à un **symbole de localisation** (pin) contenant un motif de réseau.

## 2. Logo
**Fichiers (`assets/brand/`)**

| Fichier | Usage |
|---|---|
| `original/planche-identite-v1.png` | Original, jamais modifié. |
| `logo-full.png` | Logo complet (SM + pin + « Smart Move »), fond transparent, fonds **clairs**. |
| `logo-full-small.png` | Même logo en 340 px (écrans). |
| `logo-mark.png` | SM + pin seul, fonds clairs. |
| `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `apple-touch-icon.png`, `favicon.png` | Icônes de l'application installée. Marque sur fond blanc. |

**Ce que nous avons fait** : recadré le logo dans la planche et rendu le fond transparent par détection de contraste. Les couleurs et la forme ne sont pas retouchées.

**Limite à connaître** : la planche est une image (pixels), pas un fichier vectoriel. **Il faut demander le fichier source vectoriel (SVG, AI ou PDF vectoriel)** pour : impression grand format, broderie, version **blanche/négative pour fonds sombres**, très haute résolution. Tant qu'il manque, sur fond coloré (bleu, vert, photo) le logo est placé **sur une carte blanche** (comme la page de connexion). Nous n'avons volontairement pas redessiné le logo.

**Règles**
1. Ne pas déformer : toujours conserver les proportions (largeur et hauteur ensemble).
2. Ne pas changer les couleurs, ni le recolorer en monochrome « maison ».
3. Ne pas modifier la composition (ne pas séparer SM et le texte, ne pas déplacer le pin) ; le logo complet et la marque seule sont les deux seules déclinaisons.
4. Espace libre autour : au moins la hauteur du « S ».
5. Taille minimale : logo complet 100 px de large ; marque seule 24 px.
6. Pas d'ombre portée, de contour, d'effet ni de rotation.
7. Sur photo ou fond foncé : carte blanche (voir limite ci-dessus).
8. Le logo SM reste l'identité centrale quel que soit le véhicule.

## 3. Couleurs
| Nom | HEX | Usage |
|---|---|---|
| Bleu SM | `#0073C6` | Principal : navigation, liens, boutons principaux, confiance |
| Vert SM | `#2BB673` | Actions positives : enregistrer, valider, mobilité |
| Gris SM | `#333333` | Textes et structure |
| Blanc SM | `#F3F3F3` | Fond de page, respiration |

Bleu et vert dominent. Variantes dérivées (survol, fonds doux) : `--blue-dark #005A9C`, `--green-dark #16724A`, `--blue-soft #E3F0FA`, `--green-soft #E2F5EC`.
**Couleurs fonctionnelles autorisées** (uniquement pour être compris) : rouge `#C62828` (erreur, suppression), orange `#B26A00` (alerte). Jamais de couleur de décoration autre.
Les variables sont dans `frontend/css/app.css` (`:root`). **Ne jamais écrire une couleur en dur ailleurs.**

**Contraste (mesuré, norme WCAG : 4,5:1 pour le texte courant)**
- Gris `#333333` sur blanc : 12,6:1 ✔. Blanc sur bleu `#0073C6` : 4,9:1 ✔.
- **Blanc sur le vert de marque `#2BB673` : 2,6:1 ✘ — interdit.** Sur un bouton ou une pastille verte, mettre le texte en **gris `#333333` (4,8:1 ✔)**. Pour un texte vert sur fond clair, utiliser le vert foncé `#16724A` (≥ 5:1), jamais `#2BB673`.
- Texte secondaire `#5A6068` sur `#F3F3F3` : 5,7:1 ✔. Orange fonctionnel `#8A5200` sur fond orange doux : 5,8:1 ✔.
- Vérifier à nouveau à chaque nouvelle combinaison de couleurs.

## 4. Typographie
- **Poppins**, fichiers dans `assets/brand/fonts/` (Regular 400, Bold 700), servis par l'application elle-même (pas de service externe : marche hors ligne).
- **Poppins Bold** : titres et chiffres importants. **Poppins Regular** : texte.
- Tailles : texte 16 px minimum (évite le zoom automatique sur téléphone), titre de page 24 px, sous-titre 18 px, annotation 13,6 px. Interligne 1,5.
- Repli si le fichier manque : police système.

## 5. Composants (tous dans `frontend/css/app.css`)
- **Boutons** : hauteur 48 px minimum (doigt). *Primaire* bleu ; *positif* vert (enregistrer, valider), texte gris foncé ; *discret* contour bleu ; *danger* contour rouge. **Un seul bouton principal par écran.** Libellé = verbe (« Ajouter un véhicule »).
- **Formulaires** : une colonne sur téléphone, étiquette au-dessus, texte d'aide court sous le champ, champs 48 px, clavier adapté (`tel`, `numeric`, `decimal`). Erreur en clair en haut, jamais perdue.
- **Tableaux** : défilement horizontal sur téléphone ; sur téléphone préférer des **cartes** pour les listes (véhicules, conducteurs, opérations).
- **Cartes** : fond blanc, coins 14 px, ombre légère.
- **Pastilles de statut** : mot + couleur (jamais la couleur seule) : vert = bon, orange = attention, rouge = problème, gris = inactif.
- **Fenêtres** : s'ouvrent du bas sur téléphone, centrées sur ordinateur ; Échap pour fermer.
- **Notifications** : bandeau bref en bas (vert succès, rouge erreur), 4,5 s.
- **Navigation** : barre du bas sur téléphone, colonne à gauche sur ordinateur ; icône + texte.

## 6. Icônes et illustrations
- Pictogrammes en traits (`frontend/js/icons.js`) : **génériques** (véhicule, camion, moto, pin, boîte, personne, portefeuille). **Pas de tricycle** comme illustration permanente.
- Illustrations à privilégier : mobilité multimodale, cartes et itinéraires, symboles de localisation, éléments technologiques, livraison et marchandises.
- L'image du tricycle de la planche est une **illustration de présentation** : ne pas l'intégrer à l'application.

## 7. Cohérence visuelle
Mêmes espacements (multiples de 4 px, grille de 16 px), mêmes angles arrondis, même ordre dans toutes les pages : titre → alertes → contenu → actions. Cinq espaces, un seul univers.

## 8. Erreurs à éviter
- Redessiner, étirer, recolorer le logo ou le placer sur un fond qui le rend illisible.
- Introduire une troisième couleur dominante (violet, orange…).
- Poser du texte vert clair sur fond blanc (illisible).
- Utiliser la couleur seule pour porter une information.
- Remplir un écran : une action principale, le reste secondaire.
- Du jargon (« transaction », « ledger », « sync ») : écrire « versement », « enregistré sur ce téléphone ».
- Des icônes qui ne représentent qu'un véhicule précis.
