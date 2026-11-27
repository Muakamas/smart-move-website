# shellcheck shell=bash disable=SC2034  # variables utilisées par les scripts qui incluent ce fichier
# Fonctions communes aux scripts de serveur SMART MOVE (à inclure, pas à lancer).
APP=smartmove-site
APP_USER=smartmove
ROOT=/srv/$APP
REPO=$ROOT/repo
SITE=$REPO
VENV=$ROOT/venv
DATA=/var/lib/$APP
MEDIA=$ROOT/media
STATIC=$ROOT/static
BACKUPS=/var/backups/$APP
ENVFILE=$SITE/.env
CADDYFILE=/etc/caddy/Caddyfile
# Clé d'accès en lecture au dépôt du site (clé de déploiement GitHub propre à ce dépôt).
DEPLOY_KEY=/home/$APP_USER/.ssh/site_deploy
GIT_HOST_ALIAS=github-smartmove-site

info() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
fail() { printf '\n\033[1;31mERREUR : %s\033[0m\n' "$*" >&2; exit 1; }

need_root() { [ "$(id -u)" -eq 0 ] || fail "lancez ce script avec sudo (ou en root)."; }

as_app() { sudo -u "$APP_USER" -H "$@"; }

manage() { (cd "$SITE" && as_app "$VENV/bin/python" manage.py "$@"); }

# Remplace ou ajoute CLE=valeur dans le fichier .env du site.
set_env() {
  local key=$1 value=$2
  if grep -q "^$key=" "$ENVFILE" 2>/dev/null; then
    sed -i "s|^$key=.*|$key=$value|" "$ENVFILE"
  else
    echo "$key=$value" >> "$ENVFILE"
  fi
  chown "$APP_USER:$APP_USER" "$ENVFILE"
  chmod 600 "$ENVFILE"
}

get_env() { grep -E "^$1=" "$ENVFILE" 2>/dev/null | head -1 | cut -d= -f2-; }

write_caddyfile() {
  local domain=$1
  cat > "$CADDYFILE" <<CADDY
# Généré par les scripts SMART MOVE (deploy/). Modifier via deploy/changer-domaine.sh.
$domain {
	encode zstd gzip
	request_body {
		max_size 12MB
	}
	handle_path /static/* {
		root * $STATIC
		header Cache-Control "public, max-age=31536000, immutable"
		file_server
	}
	handle_path /media/* {
		root * $MEDIA
		file_server
	}
	# Les documents des candidats ($DATA/private) ne sont JAMAIS servis ici.
	handle {
		reverse_proxy 127.0.0.1:8001
	}
	log {
		output file /var/log/caddy/$APP.log
	}
}
CADDY
  caddy validate --config "$CADDYFILE" --adapter caddyfile >/dev/null || fail "configuration Caddy invalide."
}
