# 09 — Mettre le site en ligne

**Objectif** : le site tourne sur un serveur réel, d'abord en **préproduction privée** (mot de passe, invisible pour Google), puis **ouvert au public** quand le domaine et les mentions légales sont prêts. Le site est indépendant de l'application : il peut vivre seul en attendant son lancement.

**Durée** : environ 1 heure la première fois. **Coût** : un petit serveur virtuel (VPS) coûte environ 5 à 10 USD par mois. Ces prix sont à vérifier chez l'hébergeur au moment de la commande.

## 1. Choisir et commander le serveur

Tout VPS sous **Ubuntu 24.04** convient. Hébergeurs connus, à comparer au moment de commander (prix, moyens de paiement acceptés, facturation) :

| Hébergeur | Offre d'entrée à regarder | Remarque |
|---|---|---|
| Hetzner Cloud | Petite instance partagée (2 vCPU, 4 Go) | Très bon rapport qualité/prix, centres en Allemagne et Finlande |
| OVHcloud | VPS d'entrée de gamme | Interface en français, centres en France |
| DigitalOcean | Droplet de base (1 Go) | Interface simple, paiement par carte |
| Contabo | VPS S | Prix bas, support plus lent |

**Configuration à choisir à la commande**
- Système : **Ubuntu 24.04 LTS**.
- Taille : **1 à 2 Go de mémoire** suffisent largement pour le site.
- Centre de données : **Europe**. La latence depuis Kinshasa y est acceptable pour un site vitrine.
- **Activer l'option de sauvegarde ou d'instantanés** de l'hébergeur (environ 20 % du prix). C'est la copie **hors du serveur**, en plus des sauvegardes quotidiennes faites par le site lui-même.
- Accès : si l'hébergeur propose une **clé SSH** et que vous savez l'utiliser, choisissez-la. Sinon, il vous envoie un **mot de passe root** par e-mail.

Notez l'**adresse IP** du serveur (par exemple `203.0.113.5`).

## 2. Se connecter au serveur depuis Windows

Ouvrez **PowerShell** (normalement, pas en administrateur) :

```
ssh root@203.0.113.5
```

Remplacez par votre adresse IP. À la première connexion, tapez `yes` pour accepter l'empreinte du serveur, puis le mot de passe root. Le mot de passe ne s'affiche pas pendant la saisie. Vous êtes connecté quand l'invite devient `root@…:~#`.

## 3. Envoyer le kit d'installation sur le serveur

Dans une **seconde** fenêtre PowerShell, sur votre ordinateur, depuis le dossier du site (voir [08](08_TESTER_EN_LOCAL.md) pour le récupérer) :

```
cd $HOME\Documents\smart-move-website
git pull
scp -r deploy root@203.0.113.5:/root/deploy
```

## 4. Lancer l'installation

Dans la fenêtre connectée au serveur :

```
bash /root/deploy/installer-serveur.sh
```

Le script fait tout, en 9 étapes affichées à l'écran :
- mises à jour du système et mises à jour de sécurité automatiques ;
- pare-feu ;
- utilisateur dédié ;
- installation du site ;
- HTTPS automatique (Caddy) ;
- sauvegarde quotidienne (30 jours conservés).

**Deux moments vous demandent une action :**

1. **Autoriser le serveur à lire le dépôt GitHub** (il est privé). Le script affiche une clé commençant par `ssh-ed25519 …`.
    1. Sur GitHub, ouvrez le dépôt `smart-move-website`, puis **Settings → Deploy keys → Add deploy key**.
    2. Title : `serveur site SMART MOVE`. Collez la clé. **Ne cochez pas** « Allow write access ».
    3. Cliquez sur **Add key**, puis revenez dans PowerShell et appuyez sur **Entrée**.

    Le serveur n'a accès qu'au dépôt du site, en lecture seule. Il n'a aucun accès à la plateforme. Si la clé n'est pas encore active, le script la réaffiche et attend.
2. **Créer le compte administrateur du fondateur** : un identifiant, un e-mail et un mot de passe d'au moins 12 caractères.

À la fin, le script affiche un récapitulatif. **Copiez-le dans un endroit sûr** :

```
Site            : https://203-0-113-5.sslip.io/
Administration  : https://203-0-113-5.sslip.io/gestion-xxxxxxxxxx/   (adresse confidentielle)
PRÉPRODUCTION   : identifiant « smartmove », mot de passe : xxxxxxxx
```

Sans nom de domaine, le site reçoit une **adresse provisoire** en `…sslip.io`, déjà en **HTTPS**. Elle sert à travailler en attendant le vrai domaine.

## 5. Premières vérifications

1. Ouvrez l'adresse du site. Le navigateur demande l'identifiant `smartmove` et le mot de passe de préproduction.
2. Ouvrez l'adresse de l'administration et connectez-vous. **À la première connexion**, la double authentification s'active :
    1. Installez **Google Authenticator** ou **Microsoft Authenticator** sur votre téléphone.
    2. Scannez le QR code, puis saisissez le code à six chiffres.
    3. **Notez les 10 codes de secours** affichés. Ils ne seront plus jamais montrés, et ce sont eux qui vous dépanneront si vous perdez votre téléphone.
3. Dans l'administration, allez dans **Réglages du site** et saisissez les coordonnées publiques dont vous disposez.

Pour chaque membre de l'équipe : créez son compte (Utilisateurs → Ajouter, « Statut équipe », groupe Éditeur, Recrutement ou Commercial). Il activera sa double authentification à sa première connexion.

## 6. Quand le domaine est acheté

1. Chez le vendeur du domaine, dans la **zone DNS**, créez deux enregistrements **A** :
    - `@` (le domaine nu) vers l'adresse IP du serveur ;
    - `www` vers l'adresse IP du serveur.
2. Attendez que le DNS se propage, de quelques minutes à quelques heures.
3. Sur le serveur :
   ```
   bash /srv/smartmove-site/repo/deploy/changer-domaine.sh smartmove.cd www.smartmove.cd
   ```
   Remplacez par votre domaine. Le certificat HTTPS est obtenu automatiquement.

## 7. Ouvrir le site au public

À faire **seulement** quand cette liste est complète :

- [ ] Mentions légales et politique de confidentialité complétées, puis case « validé par un juriste » cochée dans l'administration (D-02, D-03)
- [ ] Coordonnées publiques renseignées (D-04)
- [ ] Engagements de confiance validés (D-06)
- [ ] Lingala relu par un locuteur (D-13)
- [ ] Domaine définitif en place (§6)
- [ ] Données de démonstration absentes (elles ne sont jamais chargées sur le serveur)

Puis, sur le serveur :
```
bash /srv/smartmove-site/repo/deploy/preproduction.sh off
```
Pour refermer le site en cas de besoin : la même commande avec `on`, qui affiche un nouveau mot de passe.

## 8. Mettre à jour le site plus tard

Quand une nouvelle version est prête sur la branche :
```
bash /srv/smartmove-site/repo/deploy/mettre-a-jour.sh
```
Le script fait une sauvegarde, récupère le code, met à jour la base, puis redémarre le site. Vos contenus et vos demandes sont conservés.

## 9. En cas de problème

| Situation | Que faire |
|---|---|
| Le site affiche une erreur après une mise à jour | `journalctl -u smartmove-site -n 50` puis m'envoyer le résultat |
| Le certificat HTTPS n'arrive pas | Vérifier que le DNS pointe bien vers l'IP (§6) ; `journalctl -u caddy -n 50` |
| Un membre de l'équipe a perdu son téléphone et ses codes de secours | `cd /srv/smartmove-site/repo && sudo -u smartmove /srv/smartmove-site/venv/bin/python manage.py reset_2fa IDENTIFIANT`. Il réactivera la double authentification à sa connexion suivante |
| Restaurer une sauvegarde | Fichiers datés dans `/var/backups/smartmove-site/` (base `site-AAAA-MM-JJ.sqlite3`, documents `fichiers-AAAA-MM-JJ.tar.gz`) : me contacter avant de restaurer |
| Mot de passe de préproduction perdu | `bash /srv/smartmove-site/repo/deploy/preproduction.sh on` (nouveau mot de passe) |

## 10. Serveur déjà installé depuis l'ancien dépôt (plateforme)

Si le site a été installé **avant** la création du dépôt dédié (depuis `smart-move-platform`), la migration est automatique et **ne perd rien** : base, documents des candidats, images, comptes, double authentification, mot de passe de préproduction et domaine sont conservés.

1. Sur votre ordinateur : `cd $HOME\Documents\smart-move-website`, puis `scp -r deploy root@IP:/root/deploy-site`.
2. Sur le serveur : `bash /root/deploy-site/installer-serveur.sh`.
3. Ajoutez la **nouvelle** clé affichée dans les « Deploy keys » du dépôt `smart-move-website`. Une clé de déploiement GitHub ne sert qu'à un seul dépôt.
4. Une fois le site vérifié, retirez l'ancienne clé des « Deploy keys » de `smart-move-platform`.

L'ancienne copie du code est mise de côté dans `/srv/smartmove-site/ancien-depot-plateforme-…`. Vous pourrez la supprimer après quelques jours.

## 11. Limites connues

- Les scripts serveur ont été **relus et vérifiés en syntaxe**, mais pas encore exécutés sur un vrai VPS : la première installation se fera de préférence avec moi en appui. La configuration de production du site, elle, a été testée : HTTPS, préproduction, double authentification et fichiers statiques.
- L'adresse provisoire `sslip.io` dépend d'un service externe gratuit. Elle est faite pour la préproduction, pas pour le site public.
- Les e-mails d'avis internes ne sont pas encore configurés : il faut un fournisseur d'envoi (D-19). Les demandes restent consultables dans l'administration.
- Pour installer depuis un autre dépôt ou une autre branche : options `--depot proprietaire/depot` et `--branche nom` du script d'installation.
