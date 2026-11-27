#!/usr/bin/env bash
# Installe le site SMART MOVE sur un serveur Ubuntu 24.04 neuf.
#
#   sudo bash installer-serveur.sh                       # préproduction sur https://<ip>.sslip.io
#   sudo bash installer-serveur.sh --domaine smartmove.cd  # avec votre domaine (DNS déjà pointé)
#
# Options : --domaine D   --branche B   --depot proprietaire/depot   --public (sans mot de passe de préproduction)
# Le script peut être relancé sans danger : il ne détruit aucune donnée. Il migre aussi
# automatiquement une ancienne installation faite depuis le dépôt de la plateforme.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"

DOMAIN=""
BRANCH="main"
REPO_PATH="Muakamas/smart-move-website"   # dépôt GitHub dédié au site
PUBLIC=0
while [ $# -gt 0 ]; do
  case $1 in
    --domaine) DOMAIN=$2; shift 2 ;;
    --branche) BRANCH=$2; shift 2 ;;
    --depot) REPO_PATH=$2; shift 2 ;;   # forme « propriétaire/depot »
    --public) PUBLIC=1; shift ;;
    *) fail "option inconnue : $1" ;;
  esac
done

need_root
. /etc/os-release
[ "${ID:-}" = "ubuntu" ] || fail "ce script est prévu pour Ubuntu (24.04 recommandé)."

info "1/9 Mises à jour et logiciels du système"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get upgrade -yq
apt-get install -yq python3 python3-venv git sqlite3 caddy ufw unattended-upgrades
dpkg-reconfigure -f noninteractive unattended-upgrades

info "2/9 Pare-feu (SSH, HTTP, HTTPS uniquement)"
ufw allow OpenSSH >/dev/null
ufw allow 80/tcp >/dev/null
ufw allow 443/tcp >/dev/null
ufw --force enable >/dev/null

info "3/9 Utilisateur et dossiers"
id "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --home-dir /home/$APP_USER --shell /usr/sbin/nologin "$APP_USER"
mkdir -p "$ROOT" "$DATA" "$MEDIA" "$STATIC" "$BACKUPS"
chown "$APP_USER:$APP_USER" "$ROOT" "$DATA" "$MEDIA" "$STATIC"
chmod 700 "$DATA" "$BACKUPS"      # base et documents privés : seul le site y accède
chmod 750 "$MEDIA"                # images publiques : lues par Caddy (membre du groupe)
usermod -aG "$APP_USER" caddy

info "4/9 Récupération du code"
OLD_ENV=""
if [ -d "$REPO/website" ]; then
  # Ancienne installation depuis le dépôt de la plateforme : on la met de côté (rien n'est supprimé).
  OLD="$ROOT/ancien-depot-plateforme-$(date +%Y%m%d-%H%M%S)"
  info "Ancienne installation détectée : migration vers le dépôt dédié (copie conservée dans $OLD)"
  systemctl stop $APP 2>/dev/null || true
  mv "$REPO" "$OLD"
  OLD_ENV="$OLD/website/.env"
fi
SSH_DIR=/home/$APP_USER/.ssh
as_app mkdir -p "$SSH_DIR"
chmod 700 "$SSH_DIR"
[ -f "$DEPLOY_KEY" ] || as_app ssh-keygen -q -t ed25519 -N "" -C "$APP@$(hostname)" -f "$DEPLOY_KEY"
if ! grep -q "Host $GIT_HOST_ALIAS" "$SSH_DIR/config" 2>/dev/null; then
  as_app sh -c "printf 'Host %s\n  HostName github.com\n  User git\n  IdentityFile %s\n  IdentitiesOnly yes\n' $GIT_HOST_ALIAS $DEPLOY_KEY >> $SSH_DIR/config"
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
if [ -n "$OLD_ENV" ] && [ -f "$OLD_ENV" ] && [ ! -f "$ENVFILE" ]; then
  install -m 600 -o "$APP_USER" -g "$APP_USER" "$OLD_ENV" "$ENVFILE"
  echo "Réglages, secrets et mot de passe de préproduction repris de l'ancienne installation."
fi

if [ -z "$DOMAIN" ] && [ -f "$ENVFILE" ]; then
  DOMAIN=$(get_env SM_ALLOWED_HOSTS | cut -d, -f1)   # réinstallation : on garde le domaine en place
fi
if [ -z "$DOMAIN" ]; then
  IP=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if ($i=="src") print $(i+1)}')
  [ -n "$IP" ] || fail "adresse IP introuvable ; utilisez --domaine."
  DOMAIN="$(echo "$IP" | tr . -).sslip.io"
  info "Pas de domaine : adresse provisoire https://$DOMAIN"
fi

info "5/9 Environnement Python"
[ -d "$VENV" ] || { as_app python3 -m venv "$VENV"; chown -R "$APP_USER:$APP_USER" "$VENV"; }
as_app "$VENV/bin/pip" install --quiet --upgrade pip
as_app "$VENV/bin/pip" install --quiet -r "$SITE/requirements.txt"

info "6/9 Réglages (.env)"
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
if [ -z "$(get_env SM_ALLOWED_HOSTS)" ] || [ "$(get_env SM_ALLOWED_HOSTS | cut -d, -f1)" != "$DOMAIN" ]; then
  set_env SM_ALLOWED_HOSTS "$DOMAIN"
  set_env SM_CSRF_TRUSTED_ORIGINS "https://$DOMAIN"
fi
CADDY_HOSTS=$(get_env SM_ALLOWED_HOSTS | sed 's/,/, /g')

info "7/9 Base de données, contenu et fichiers statiques"
[ -f "$DATA/site.sqlite3" ] && /etc/cron.daily/$APP-sauvegarde 2>/dev/null || true
manage migrate --noinput -v 0
manage load_site_content
manage setup_roles
manage collectstatic --noinput -v 0
manage check --deploy --fail-level ERROR

info "8/9 Services (site, HTTPS, sauvegardes)"
cat > /etc/systemd/system/$APP.service <<UNIT
[Unit]
Description=Site web SMART MOVE (gunicorn)
After=network.target

[Service]
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$SITE
ExecStart=$VENV/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8001 --workers 3 --timeout 60 --access-logfile -
Restart=always
UMask=0027
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ProtectHome=read-only

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now $APP >/dev/null
systemctl restart $APP
write_caddyfile "$CADDY_HOSTS"
systemctl restart caddy   # redémarrage complet : prise en compte du groupe (lecture des images)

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

info "9/9 Compte administrateur"
if ! manage shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)" >/dev/null 2>&1; then
  echo "Créez le compte du fondateur (mot de passe de 12 caractères minimum) :"
  manage createsuperuser
fi

ADMIN=$(get_env SM_ADMIN_PATH)
PREVIEW=$(get_env SM_PREVIEW_PASSWORD)
echo
echo "================================================================"
echo " Site SMART MOVE installé"
echo "   Site            : https://$DOMAIN/"
echo "   Administration  : https://$DOMAIN/$ADMIN    (gardez cette adresse confidentielle)"
if [ -n "$PREVIEW" ]; then
echo "   PRÉPRODUCTION   : identifiant « smartmove », mot de passe : $PREVIEW"
echo "                     (ouvrir au public : sudo bash $SITE/deploy/preproduction.sh off)"
fi
echo "   Sauvegardes     : $BACKUPS (chaque jour, 30 jours)"
echo " Le certificat HTTPS peut prendre une minute à être obtenu."
echo "================================================================"
