# 08 — Tester le site sur votre ordinateur

Durée : environ 10 minutes la première fois, puis quelques secondes. Le site tourne **uniquement sur votre ordinateur** (adresse `127.0.0.1`) : rien n'est publié, rien n'est envoyé à l'extérieur.

## 1. Prérequis (une seule fois)

| Outil | Windows | macOS / Linux |
|---|---|---|
| **Python 3.10 ou plus récent** | https://www.python.org/downloads/ : cochez **« Add python.exe to PATH »** pendant l'installation | macOS : https://www.python.org/downloads/ ; Linux : souvent déjà installé (`python3 --version`) |
| **Git** | https://git-scm.com/download/win | Souvent déjà installé (`git --version`) |

Ce sont les mêmes prérequis que pour la plateforme. Si vous l'avez déjà installée sur votre ordinateur, vous avez tout ce qu'il faut.

## 2. Récupérer le code (une seule fois)

Ouvrez PowerShell **normalement** (pas en administrateur), puis tapez une commande à la fois :

```
cd $HOME\Documents
git clone https://github.com/Muakamas/smart-move-website.git
cd smart-move-website
```

Le dépôt est privé : GitHub peut vous demander de vous connecter.

**Les fois suivantes**, pour récupérer la dernière version :
```
cd $HOME\Documents\smart-move-website
git pull
```

## 3. Lancer le site (une commande)

Depuis le dossier `smart-move-website` :

**Windows (PowerShell)**
```
.\scripts\demarrer.ps1 -Demo
```
Si Windows refuse d'exécuter le script (« l'exécution de scripts est désactivée »), lancez une seule fois `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis recommencez.

**macOS / Linux**
```
./scripts/demarrer.sh --demo
```

Le script installe ce qu'il faut (la première fois seulement), prépare la base et le contenu, puis **vous demande de créer votre compte administrateur** : un identifiant, un e-mail et un mot de passe d'**au moins 12 caractères**. Le mot de passe ne s'affiche pas pendant la saisie, c'est normal. Il lance ensuite le site.

L'option `-Demo` (ou `--demo`) ajoute des données fictives, toutes marquées **[DÉMO]** : 30 demandes avec leurs origines, une actualité et une offre d'emploi. Pour les retirer : `.venv\Scripts\python manage.py load_demo_data --remove` (Windows) ou `.venv/bin/python manage.py load_demo_data --remove` (macOS / Linux).

Quand la console affiche les adresses du site, ouvrez dans votre navigateur :
- **Site** : http://127.0.0.1:8000/
- **Administration** : http://127.0.0.1:8000/gestion/

Pour **arrêter** : `Ctrl+C` dans la fenêtre de commande. Pour **relancer** plus tard : la même commande, sans `-Demo`. Vos données sont conservées.

> **Ancienne copie** : le site se trouvait auparavant dans le dossier `website` du dépôt `smart-move-platform`. Cette copie n'est plus mise à jour ; utilisez désormais `smart-move-website`. Vos données de test locales ne sont pas reprises : relancez simplement le script avec `-Demo`.

## 4. Tester sur votre téléphone (facultatif)

Le téléphone et l'ordinateur doivent être sur le **même réseau Wi-Fi**.

1. Trouvez l'adresse de l'ordinateur sur le réseau. Windows : `ipconfig`, ligne « Adresse IPv4 », par exemple `192.168.1.20`. macOS : Réglages → Wi-Fi → Détails.
2. Créez le fichier `.env` à la racine du dossier avec ces deux lignes (remplacez l'adresse) :
   ```
   SM_DEBUG=1
   SM_ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.20
   ```
3. Lancez le serveur ouvert au réseau local, depuis le dossier du site : `.venv\Scripts\python manage.py runserver 0.0.0.0:8000` (Windows) ou `.venv/bin/python manage.py runserver 0.0.0.0:8000` (macOS / Linux).
4. Sur le téléphone, ouvrez `http://192.168.1.20:8000/`. Windows peut demander d'autoriser Python dans le pare-feu : acceptez pour les **réseaux privés** uniquement.

## 5. Parcours de test conseillés (environ 30 minutes)

Cochez au fur et à mesure et notez vos remarques (page, langue, capture d'écran si possible).

**Site public**
- [ ] Page d'accueil sur ordinateur puis sur téléphone : lisibilité, image de marque, deux piliers FLEET et MARKETPLACE.
- [ ] Menu : chaque entrée ouvre la bonne page ; menu mobile (icône ☰) sur téléphone.
- [ ] **Langues** : passez de FR à EN puis à LN sur plusieurs pages. Vous devez rester sur la même page. Notez les textes lingala à corriger.
- [ ] **Textes** : y a-t-il une phrase inexacte, trop prometteuse ou qui ne correspond pas à la réalité de SMART MOVE ?
- [ ] **Formulaire chauffeur** : envoyez une candidature avec une photo en pièce jointe. Le message « Merci, votre demande a bien été envoyée » doit apparaître.
- [ ] **Erreurs** : envoyez un formulaire avec un numéro de téléphone invalide, sans cocher le consentement, ou avec un fichier Word. Les messages doivent être clairs.
- [ ] **Lien suivi** : ouvrez http://127.0.0.1:8000/fr/?utm_source=facebook&utm_medium=social&utm_campaign=essai, puis envoyez un message depuis la page Contact. L'origine « facebook / essai » doit apparaître dans l'administration.

**Administration** (http://127.0.0.1:8000/gestion/)
- [ ] **Textes du site** : recherchez « Se déplacer », modifiez le texte, enregistrez, puis rechargez l'accueil. Le changement est immédiat.
- [ ] **Candidatures chauffeurs** : ouvrez votre candidature, téléchargez la pièce jointe, changez l'état en « Contacté », ajoutez une note.
- [ ] **Origine des demandes** (lien en haut de l'accueil de l'administration) : lisez les tableaux, puis créez un lien suivi.
- [ ] **Réglages du site** : saisissez un numéro WhatsApp et vérifiez le bouton sur la page Contact.
- [ ] **Actualités** : créez une actualité, cochez « publié », vérifiez-la sur le site et dans les trois langues.
- [ ] **Rôles** : créez un utilisateur « Commercial » (Utilisateurs → Ajouter, cochez « Statut équipe », groupe « Commercial »), connectez-vous avec lui dans une fenêtre privée, et vérifiez qu'il ne voit pas les candidatures chauffeurs.

## 6. Commandes utiles

Depuis le dossier `smart-move-website`, en remplaçant `PY` par `.venv\Scripts\python` (Windows) ou `.venv/bin/python` (macOS / Linux) :

| Besoin | Commande |
|---|---|
| Lancer les tests automatiques (40) | `PY manage.py test tests` |
| Retirer les données de démonstration | `PY manage.py load_demo_data --remove` |
| Avancement des traductions | `PY manage.py texts_status` |
| Créer un autre administrateur | `PY manage.py createsuperuser` |
| Repartir de zéro | Arrêter le site, supprimer le dossier `data`, relancer le script |

## 7. Problèmes fréquents

| Message | Solution |
|---|---|
| `python` ou `py` n'est pas reconnu | Réinstaller Python en cochant « Add python.exe to PATH », puis rouvrir PowerShell |
| L'exécution de scripts est désactivée | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, une seule fois |
| `Error: That port is already in use` | Le site tourne déjà dans une autre fenêtre : fermez-la, ou utilisez le port 8001 |
| `This password is too short` | Le mot de passe doit faire au moins 12 caractères et ne pas être trop courant |
| `Bad Request (400)` sur le téléphone | Ajoutez l'adresse de l'ordinateur à `SM_ALLOWED_HOSTS` dans `.env` (§4) |
| Trop de tentatives de connexion | Protection après 10 échecs : attendre 15 minutes, ou arrêter et relancer le site |
