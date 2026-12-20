# 09 — Mettre le site en ligne sur smartmovecongo.com

**Situation** : le site s'installe sur **le serveur qui héberge déjà la plateforme SMART MOVE**. Le site public est servi sur **https://smartmovecongo.com** ; `www.smartmovecongo.com` y est redirigé. L'application est servie sur **https://app.smartmovecongo.com** et gérée séparément.

**Garanties des scripts** : le site s'ajoute **à côté** de la plateforme.
- La configuration existante du serveur web n'est jamais remplacée : le site a son propre fichier.
- Chaque fichier modifié est sauvegardé et validé avant d'être rechargé. En cas d'erreur, tout est remis en l'état.
- Le rechargement se fait à chaud : la plateforme n'est pas interrompue.
- Les autres services ne sont pas mis à jour, et le pare-feu n'est pas activé d'office.
- Le site a son propre utilisateur (`smartmove-site`), ses propres dossiers, son propre port interne et ses propres sauvegardes.

> Faites la première installation **avec une personne qui connaît le serveur de la plateforme**, ou avec mon appui en direct.

## Étape 0 — DNS chez le fournisseur du domaine

Dans la zone DNS de `smartmovecongo.com`, créez ou vérifiez ces enregistrements **A**, tous vers l'adresse IP du serveur :

| Nom | Type | Valeur |
|---|---|---|
| `@` (smartmovecongo.com) | A | IP du serveur |
| `www` | A | IP du serveur |
| `app` | A | IP du serveur (pour l'application) |

**Attention** : si `smartmovecongo.com` est **déjà utilisé par la plateforme** (par exemple comme adresse de l'application), il faut d'abord déplacer l'application sur `app.smartmovecongo.com`. C'est une opération sur la plateforme, à faire séparément. Le script le détecte et s'arrête sans rien casser.

## Étape 1 — Se connecter au serveur

Depuis PowerShell sur votre ordinateur :
```
ssh root@IP-DU-SERVEUR
```
Remplacez par l'adresse du serveur. Ne collez **jamais** cette adresse ni de mot de passe dans un message public.

## Étape 2 — Envoyer les scripts

Dans une **seconde** fenêtre PowerShell, sur votre ordinateur :
```
cd $HOME\Documents\smart-move-website
git pull
scp -r deploy root@IP-DU-SERVEUR:/root/deploy-site
```

### Variante sans copie de fichiers (Termius, téléphone, tablette)
Le serveur récupère lui-même les scripts sur GitHub, avec une clé d'accès **temporaire** en lecture seule :
```
sudo -i
apt-get install -y git
ssh-keygen -t ed25519 -N "" -C "amorcage site SMART MOVE" -f /root/.ssh/site_amorcage
cat /root/.ssh/site_amorcage.pub
```
Ajoutez la clé affichée dans GitHub (dépôt **smart-move-website**, puis **Settings → Deploy keys → Add deploy key**). Title : `amorçage temporaire`. **Ne cochez pas** « Allow write access ». Puis :
```
GIT_SSH_COMMAND="ssh -i /root/.ssh/site_amorcage -o StrictHostKeyChecking=accept-new" git clone --depth 1 git@github.com:Muakamas/smart-move-website.git /root/deploy-site-depot
ln -sfn /root/deploy-site-depot/deploy /root/deploy-site
```
Après l'installation (étape 4), supprimez cette clé temporaire **dans GitHub** et sur le serveur : `rm /root/.ssh/site_amorcage*`.

## Étape 3 — Diagnostic (lecture seule, ne modifie rien)

Sur le serveur :
```
bash /root/deploy-site/diagnostic-serveur.sh
```
Il affiche :
- le serveur web en place (Caddy, nginx, Docker…) ;
- les adresses déjà servies ;
- les ports occupés ;
- l'état du DNS de `smartmovecongo.com`.

Il n'affiche **aucun secret**. **Envoyez-moi le résultat complet avant d'aller plus loin** : je confirme que l'installation automatique convient à ce serveur.

| Serveur web détecté | Ce que fait l'installation |
|---|---|
| **Caddy** | Ajoute le fichier `/etc/caddy/smartmove-site.caddy` et une ligne `import` dans le Caddyfile, valide, puis recharge à chaud |
| **nginx** | Ajoute `/etc/nginx/sites-available/smartmove-site.conf`, valide (`nginx -t`), recharge, puis obtient le certificat HTTPS (certbot) |
| **Aucun** | Installe Caddy, avec HTTPS automatique |
| Apache ou Docker sur les ports web | **S'arrête sans rien modifier** : intégration à faire à la main, avec moi |

## Étape 4 — Installation

```
bash /root/deploy-site/installer-serveur.sh
```

Deux moments vous demandent une action :

1. **Clé d'accès au dépôt** (lecture seule).
    1. Le script affiche une clé `ssh-ed25519 …`.
    2. Sur GitHub, ouvrez le dépôt **smart-move-website**, puis **Settings → Deploy keys → Add deploy key**. Title : `serveur site SMART MOVE`. Collez la clé, **sans cocher** « Allow write access ».
    3. Revenez dans le terminal et appuyez sur **Entrée**.
2. **Compte administrateur du fondateur** : un identifiant, un e-mail et un mot de passe d'au moins 12 caractères.

Avec nginx, le script demande aussi un e-mail pour les alertes du certificat HTTPS.

À la fin, **copiez le récapitulatif dans un endroit sûr** : adresse de l'administration et mot de passe de préproduction.

## Étape 5 — Vérifications

1. https://smartmovecongo.com demande l'identifiant `smartmove` et le mot de passe de préproduction.
2. https://www.smartmovecongo.com redirige vers https://smartmovecongo.com.
3. **L'application fonctionne toujours** sur son adresse habituelle.
4. Administration : à la première connexion, activez la **double authentification** (QR code, puis 10 codes de secours à noter).
5. **Réglages du site** :
   - coordonnées publiques, réseaux sociaux ;
   - **adresse de l'application** `https://app.smartmovecongo.com`. Les adresses de test sont refusées.
   - Quand l'application est ouverte au public sur cette adresse : **État de l'application = « Ouverte au public »**. Tous les boutons du site deviennent alors « Ouvrir l'application ».

## Synchronisation prudente des pages légales déjà installées

Après la mise à jour du dépôt sur le serveur, prévisualisez les changements proposés :

```bash
cd /srv/smartmove-site/repo
sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py sync_seeded_legal_pages
```

La commande ne touche qu'aux pages légales de départ qui correspondent encore exactement à leur contenu initial. Elle ignore toute page modifiée dans l'administration ou déjà marquée « validée par un juriste ». Si l'aperçu est correct, appliquez :

```bash
sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py sync_seeded_legal_pages --apply
```

La commande est idempotente : une seconde exécution indique que les pages sont déjà à jour. Faites une sauvegarde de la base avant l'application.

La FAQ de départ se synchronise de la même façon (questions retouchées dans l'administration laissées intactes, questions supprimées non recréées) :

```bash
sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py sync_seeded_faq
sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py sync_seeded_faq --apply
```

Coordonnées publiques confirmées (téléphone, WhatsApp, e-mail, horaires en trois langues, adresse, Instagram) :

```bash
sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py configure_public_site_settings
```

## Étape 6 — Ouverture au public

Quand la liste suivante est complète :
- [ ] mentions légales et confidentialité complétées, puis case « validé par un juriste » cochée ;
- [ ] coordonnées publiques renseignées ;
- [ ] engagements de confiance et phrase sur le paiement validés (voir [05](05_DECISIONS_EN_ATTENTE.md)) ;
- [ ] lingala relu.

```
bash /srv/smartmove-site/repo/deploy/preproduction.sh off
```
Faites ensuite les démarches du guide [10_REFERENCEMENT.md](10_REFERENCEMENT.md) (Search Console, fiche Google).

## Plus tard

| Besoin | Commande (sur le serveur) |
|---|---|
| Mettre à jour le site | `bash /srv/smartmove-site/repo/deploy/mettre-a-jour.sh` |
| Changer ou ajouter un domaine | `bash /srv/smartmove-site/repo/deploy/changer-domaine.sh smartmovecongo.com www.smartmovecongo.com` |
| Refermer le site (nouveau mot de passe) | `bash /srv/smartmove-site/repo/deploy/preproduction.sh on` |
| Membre de l'équipe sans téléphone ni codes de secours | `cd /srv/smartmove-site/repo && sudo -u smartmove-site /srv/smartmove-site/venv/bin/python manage.py reset_2fa IDENTIFIANT` |
| Voir les erreurs du site | `journalctl -u smartmove-site -n 50` |
| Restreindre l'administration à certaines adresses IP | Ajouter `SM_ADMIN_ALLOWED_IPS=…` dans `/srv/smartmove-site/repo/.env`, puis `systemctl restart smartmove-site` |

Sauvegardes : chaque jour dans `/var/backups/smartmove-site/` (30 jours). Ajoutez une copie **hors du serveur** (option de sauvegarde de l'hébergeur).

## Ce qui a été vérifié, et ce qui ne l'a pas été

- **Vérifié** : la configuration Caddy générée a été validée et exécutée avec un vrai Caddy. Le site, les fichiers statiques et les images fonctionnent, et les documents des candidats sont inaccessibles, y compris par contournement de chemin. L'ajout à une configuration existante, la relance et le retour arrière quand un domaine est déjà pris ont aussi été testés. Les scripts passent ShellCheck.
- **Non vérifié** : nginx n'était pas disponible pour le test ; sa configuration a seulement été relue. L'installation complète n'a pas été exécutée sur votre serveur. C'est pour cela que le diagnostic de l'étape 3 vient d'abord.
