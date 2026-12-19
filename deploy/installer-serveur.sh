#!/usr/bin/env bash
# Installe le site SMART MOVE sur un serveur Ubuntu (24.04 recommandé), y compris un serveur
# qui héberge DÉJÀ d'autres services (la plateforme SMART MOVE) : le site s'ajoute à côté.
#
#   sudo bash installer-serveur.sh
#   sudo bash installer-serveur.sh --domaines smartmovecongo.com,www.smartmovecongo.com
#
# Options : --domaines D1,D2 (le premier est l'adresse officielle)  --branche B
#           --depot proprietaire/depot  --public (sans mot de passe de préproduction)
#
# Garanties : aucune configuration existante n'est remplacée ; chaque fichier modifié est
# sauvegardé et validé, et remis en l'état en cas d'erreur. Le script peut être relancé.
# Lancez d'abord deploy/diagnostic-serveur.sh (lecture seule).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
set -E
trap 'fail "arrêt inattendu (ligne $LINENO : $BASH_COMMAND). Rien n'"'"'est perdu : envoyez ce message à l'"'"'équipe technique, corrigez puis relancez."' ERR

HOSTS="smartmovecongo.com,www.smartmovecongo.com"
BRANCH="main"
REPO_PATH="Muakamas/smart-move-website"
PUBLIC=0
while [ $# -gt 0 ]; do
  case $1 in
    --domaines) HOSTS=$2; shift 2 ;;
    --branche) BRANCH=$2; shift 2 ;;
    --depot) REPO_PATH=$2; shift 2 ;;
    --public) PUBLIC=1; shift ;;
    *) fail "option inconnue : $1" ;;
  esac
done
CANONICAL=${HOSTS%%,*}

need_root
. /etc/os-release
[ "${ID:-}" = "ubuntu" ] || fail "ce script est prévu pour Ubuntu (24.04 recommandé)."

info "1/10 Analyse du serveur"
MODE=$(conf_get WEB_MODE)
if [ -z "$MODE" ]; then
  case $(detect_web) in
    caddy) MODE=caddy ;;
    nginx) MODE=nginx ;;
    aucun) MODE=caddy-neuf ;;
    apache) fail "Apache sert déjà ce serveur : intégration automatique non prévue. Envoyez le résultat de diagnostic-serveur.sh." ;;
    docker) fail "les ports web (80/443) sont tenus par un conteneur Docker : intégration automatique non prévue. Envoyez le résultat de diagnostic-serveur.sh." ;;
    *) fail "un service inconnu tient les ports web (80/443). Envoyez le résultat de diagnostic-serveur.sh." ;;
  esac
fi
SHARED=0; [ "$MODE" = "caddy-neuf" ] || SHARED=1
if [ -d "$ROOT" ] && [ ! -f "$ROOT/.installe-par-smart-move-website" ]; then
  fail "$ROOT existe déjà et n'a pas été créé par ce script : arrêt par sécurité."
fi
echo "Serveur web : $MODE   ·   serveur partagé : $([ $SHARED = 1 ] && echo oui || echo non)"
echo "Adresse officielle : https://$CANONICAL   ·   toutes les adresses : $HOSTS"
check_dns "$HOSTS"

info "2/10 Logiciels nécessaires"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
if [ "$SHARED" = 0 ]; then apt-get upgrade -yq; fi   # serveur partagé : on ne met pas à jour les autres services
PKGS="python3 python3-venv git sqlite3 unattended-upgrades fail2ban curl"
[ "$MODE" = "caddy-neuf" ] && PKGS="$PKGS caddy"
[ "$MODE" = "nginx" ] && PKGS="$PKGS certbot python3-certbot-nginx"
# shellcheck disable=SC2086
apt-get install -yq $PKGS
dpkg-reconfigure -f noninteractive unattended-upgrades
systemctl enable --now fail2ban >/dev/null 2>&1 || true   # bannit les adresses qui forcent SSH

info "3/10 Pare-feu"
if ufw status 2>/dev/null | grep -q "Status: active"; then
  ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
  echo "Pare-feu actif : ports web autorisés (règles existantes inchangées)."
elif [ "$SHARED" = 0 ]; then
  ufw allow OpenSSH >/dev/null; ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
  ufw --force enable >/dev/null
else
  warn "pare-feu inactif : non activé automatiquement pour ne pas couper la plateforme. À décider avec l'équipe (voir docs/09)."
fi

info "4/10 Utilisateur et dossiers"
id "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --home-dir /home/$APP_USER --shell /usr/sbin/nologin "$APP_USER"
mkdir -p "$ROOT" "$DATA" "$MEDIA" "$STATIC" "$BACKUPS"
touch "$ROOT/.installe-par-smart-move-website"
chown "$APP_USER:$APP_USER" "$ROOT" "$DATA" "$MEDIA" "$STATIC"
chmod 700 "$DATA" "$BACKUPS"   # base et documents des candidats : seul le site y accède
chmod 755 "$ROOT" "$MEDIA" "$STATIC"   # images publiques et fichiers statiques : lus par le serveur web

info "5/10 Récupération du code"
SSH_DIR=/home/$APP_USER/.ssh
as_app mkdir -p "$SSH_DIR"; chmod 700 "$SSH_DIR"
[ -f "$DEPLOY_KEY" ] || as_app ssh-keygen -q -t ed25519 -N "" -C "$APP@$(hostname)" -f "$DEPLOY_KEY"
if ! grep -q "Host $GIT_HOST_ALIAS" "$SSH_DIR/config" 2>/dev/null; then
  as_app sh -c "printf 'Host %s\\n  HostName github.com\\n  User git\\n  IdentityFile %s\\n  IdentitiesOnly yes\\n' $GIT_HOST_ALIAS $DEPLOY_KEY >> $SSH_DIR/config"
  chmod 600 "$SSH_DIR/config"
fi
grep -q "^github.com" "$SSH_DIR/known_hosts" 2>/dev/null || as_app sh -c "ssh-keyscan -t ed25519 github.com >> $SSH_DIR/known_hosts 2>/dev/null"
REPO_URL="git@$GIT_HOST_ALIAS:$REPO_PATH.git"
if [ ! -d "$REPO/.git" ]; then
  until as_app git ls-remote --heads "$REPO_URL" >/dev/null 2>&1; do
    echo
    echo "Autorisez ce serveur à LIRE le dépôt $REPO_PATH :"
    echo "GitHub > dépôt $REPO_PATH > Settings > Deploy keys > Add deploy key"
    echo "  Title : serveur site SMART MOVE      (NE PAS cocher « Allow write access »)"
    echo "  Key   :"
    cat "$DEPLOY_KEY.pub"
    echo
    read -r -p "Appuyez sur Entrée quand la clé est ajoutée sur GitHub (Ctrl+C pour abandonner)… " _
  done
  as_app git clone --quiet --branch "$BRANCH" "$REPO_URL" "$REPO" || fail "clonage impossible : vérifiez le nom de la branche « $BRANCH »."
else
  (cd "$REPO" && as_app git pull --ff-only --quiet)
fi

info "6/10 Environnement Python"
[ -d "$VENV" ] || as_app python3 -m venv "$VENV"
as_app "$VENV/bin/pip" install --quiet --upgrade pip
as_app "$VENV/bin/pip" install --quiet -r "$SITE/requirements.txt"

info "7/10 Réglages (.env)"
PORT=$(conf_get PORT); [ -n "$PORT" ] || PORT=$(free_port)
conf_set PORT "$PORT"; conf_set WEB_MODE "$MODE"
if [ ! -f "$ENVFILE" ]; then
  rand() { "$VENV/bin/python" -c "import secrets; print(secrets.token_urlsafe($1))"; }
  install -m 600 -o "$APP_USER" -g "$APP_USER" /dev/null "$ENVFILE"
  cat > "$ENVFILE" <<ENV
SM_DEBUG=0
SM_SECRET_KEY=$(rand 50)
SM_IP_SALT=$(rand 32)
SM_ADMIN_PATH=gestion-$("$VENV/bin/python" -c "import secrets; print(secrets.token_hex(5))")/
SM_DATA_DIR=$DATA
SM_MEDIA_ROOT=$MEDIA
SM_STATIC_ROOT=$STATIC
SM_BEHIND_PROXY=1
SM_REQUIRE_2FA=1
SM_PREVIEW_PASSWORD=$( [ "$PUBLIC" = 1 ] && echo "" || rand 12 )
ENV
fi
set_env SM_ALLOWED_HOSTS "$HOSTS"
set_env SM_CSRF_TRUSTED_ORIGINS "$(for h in ${HOSTS//,/ }; do printf 'https://%s,' "$h"; done | sed 's/,$//')"
set_env SM_CANONICAL_HOST "$CANONICAL"

info "8/10 Base de données, contenu et fichiers statiques"
[ -f "$DATA/site.sqlite3" ] && [ -x /etc/cron.daily/$APP-sauvegarde ] && /etc/cron.daily/$APP-sauvegarde
manage migrate --noinput -v 0
manage load_site_content
manage setup_roles
manage collectstatic --noinput -v 0
manage check --deploy --fail-level ERROR

info "9/10 Service du site, serveur web et sauvegardes"
cat > /etc/systemd/system/$APP.service <<UNIT
[Unit]
Description=Site web SMART MOVE (gunicorn)
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$SITE
ExecStart=$VENV/bin/gunicorn config.wsgi:application --bind 127.0.0.1:$PORT --workers 3 --timeout 60 --access-logfile -
Restart=always
UMask=0027
NoNewPrivileges=true
PrivateTmp=true
PrivateDevices=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=$DATA $MEDIA
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictSUIDSGID=true
LockPersonality=true

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now $APP >/dev/null
systemctl restart $APP
sleep 2
systemctl is-active --quiet $APP || fail "le site ne démarre pas : journalctl -u $APP -n 50"
configure_web "$MODE" "$HOSTS" "$CANONICAL" "$PORT"

cat > /etc/cron.daily/$APP-sauvegarde <<CRON
#!/bin/sh
# Sauvegarde quotidienne du site SMART MOVE (base + documents + images), 30 jours conservés.
set -e
D=$BACKUPS; T=\$(date +%F)
sqlite3 $DATA/site.sqlite3 ".backup '\$D/site-\$T.sqlite3'"
tar -czf "\$D/fichiers-\$T.tar.gz" -C $DATA private -C $ROOT media 2>/dev/null || true
chmod 600 "\$D"/*
find "\$D" -type f -mtime +30 -delete
CRON
chmod 755 /etc/cron.daily/$APP-sauvegarde

info "10/10 Compte administrateur"
if ! manage shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)" >/dev/null 2>&1; then
  echo "Créez le compte du fondateur (mot de passe de 12 caractères minimum) :"
  manage createsuperuser
fi

ADMIN=$(get_env SM_ADMIN_PATH)
PREVIEW=$(get_env SM_PREVIEW_PASSWORD)
echo
echo "================================================================"
echo " Site SMART MOVE installé"
echo "   Site            : https://$CANONICAL/"
echo "   Administration  : https://$CANONICAL/$ADMIN    (gardez cette adresse confidentielle)"
if [ -n "$PREVIEW" ]; then
echo "   PRÉPRODUCTION   : identifiant « smartmove », mot de passe : $PREVIEW"
echo "                     (ouvrir au public : sudo bash $SITE/deploy/preproduction.sh off)"
fi
echo "   Serveur web     : $MODE (port interne $PORT)   ·   Sauvegardes : $BACKUPS"
echo " Le certificat HTTPS peut prendre une minute à être obtenu."
echo "================================================================"
