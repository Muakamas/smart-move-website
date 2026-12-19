# shellcheck shell=bash disable=SC2034  # variables utilisées par les scripts qui incluent ce fichier
# Fonctions communes aux scripts de serveur SMART MOVE (à inclure, pas à lancer).
#
# Principe : le serveur peut déjà héberger d'autres services (la plateforme SMART MOVE).
# Ces scripts AJOUTENT le site à côté, sans jamais remplacer une configuration existante :
# chaque fichier modifié est sauvegardé, validé, et restauré en cas d'erreur.
APP=smartmove-site
APP_USER=smartmove-site
ROOT=/srv/$APP
REPO=$ROOT/repo
SITE=$REPO
VENV=$ROOT/venv
DATA=/var/lib/$APP
MEDIA=$ROOT/media
STATIC=$ROOT/static
BACKUPS=/var/backups/$APP
ENVFILE=$SITE/.env
CONF=/etc/$APP.conf                 # mode du serveur web et port interne choisis à l'installation
CADDY_MAIN=/etc/caddy/Caddyfile
CADDY_SITE=/etc/caddy/$APP.caddy
NGINX_SITE=/etc/nginx/sites-available/$APP.conf
NGINX_LINK=/etc/nginx/sites-enabled/$APP.conf
# Clé d'accès en lecture au dépôt du site (clé de déploiement GitHub propre à ce dépôt).
DEPLOY_KEY=/home/$APP_USER/.ssh/site_deploy
GIT_HOST_ALIAS=github-smartmove-site

info() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33mATTENTION : %s\033[0m\n' "$*"; }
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

# « || true » : un fichier ou une clé absents donnent une valeur vide, jamais un arrêt du script (set -e).
get_env() { { grep -E "^$1=" "$ENVFILE" 2>/dev/null || true; } | head -1 | cut -d= -f2-; }

conf_get() { { grep -E "^$1=" "$CONF" 2>/dev/null || true; } | head -1 | cut -d= -f2-; }

conf_set() {
  touch "$CONF"; chmod 644 "$CONF"
  if grep -q "^$1=" "$CONF"; then sed -i "s|^$1=.*|$1=$2|" "$CONF"; else echo "$1=$2" >> "$CONF"; fi
}

port_in_use() { ss -Hltn "sport = :$1" 2>/dev/null | grep -q .; }

# Premier port interne libre pour le site (8101 à 8199).
free_port() {
  local p
  for p in $(seq 8101 8199); do port_in_use "$p" || { echo "$p"; return; }; done
  fail "aucun port libre entre 8101 et 8199."
}

# Qui sert déjà les ports 80/443 ? caddy | nginx | apache | docker | autre | aucun
detect_web() {
  if systemctl is-active --quiet caddy 2>/dev/null; then echo caddy; return; fi
  if systemctl is-active --quiet nginx 2>/dev/null; then echo nginx; return; fi
  if systemctl is-active --quiet apache2 2>/dev/null; then echo apache; return; fi
  local owner
  owner=$(ss -Hltnp '( sport = :80 or sport = :443 )' 2>/dev/null | head -1)
  if [ -z "$owner" ]; then echo aucun
  elif echo "$owner" | grep -q docker; then echo docker
  else echo autre; fi
}

# Bloc Caddy du site, écrit dans un fichier séparé (jamais dans le Caddyfile principal).
caddy_block() {
  local hosts=$1 canonical=$2 port=$3 h others=""
  for h in ${hosts//,/ }; do [ "$h" = "$canonical" ] || others="$others $h"; done
  echo "# Site web SMART MOVE — généré par deploy/ (dépôt smart-move-website). Ne pas modifier à la main."
  echo "$canonical {"
  cat <<CADDY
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
		reverse_proxy 127.0.0.1:$port
	}
	log {
		output file /var/log/caddy/$APP.log
	}
}
CADDY
  if [ -n "${others// /}" ]; then
    echo
    echo "# Variantes (www…) : redirection permanente vers l'adresse officielle."
    echo "${others# } {"
    echo "	redir https://$canonical{uri} permanent"
    echo "}"
  fi
}

nginx_block() {
  local hosts=$1 port=$2
  cat <<NGINX
# Site web SMART MOVE — généré par deploy/ (dépôt smart-move-website). Ne pas modifier à la main.
server {
    listen 80;
    listen [::]:80;
    server_name ${hosts//,/ };
    client_max_body_size 12m;
    access_log /var/log/nginx/$APP.access.log;
    error_log /var/log/nginx/$APP.error.log;

    location /static/ {
        alias $STATIC/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    location /media/ {
        alias $MEDIA/;
    }
    # Les documents des candidats ($DATA/private) ne sont JAMAIS servis ici.
    location / {
        proxy_pass http://127.0.0.1:$port;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-For \$remote_addr;
        proxy_read_timeout 60s;
    }
}
NGINX
}

# Installe ou met à jour la configuration du serveur web, avec sauvegarde et retour arrière.
configure_web() {
  local mode=$1 hosts=$2 canonical=$3 port=$4 stamp
  stamp=$(date +%Y%m%d-%H%M%S)
  case $mode in
    caddy-neuf)
      [ -f "$CADDY_MAIN" ] && cp -a "$CADDY_MAIN" "$CADDY_MAIN.avant-$APP-$stamp"
      { echo "import $CADDY_SITE"; } > "$CADDY_MAIN"
      caddy_block "$hosts" "$canonical" "$port" > "$CADDY_SITE"
      caddy validate --config "$CADDY_MAIN" --adapter caddyfile >/dev/null 2>&1 || fail "configuration Caddy invalide."
      systemctl restart caddy ;;
    caddy)
      cp -a "$CADDY_MAIN" "$CADDY_MAIN.avant-$APP-$stamp"
      [ -f "$CADDY_SITE" ] && cp -a "$CADDY_SITE" "$CADDY_SITE.avant-$stamp"
      caddy_block "$hosts" "$canonical" "$port" > "$CADDY_SITE"
      grep -qxF "import $CADDY_SITE" "$CADDY_MAIN" || printf '\n# Site web SMART MOVE\nimport %s\n' "$CADDY_SITE" >> "$CADDY_MAIN"
      if ! caddy validate --config "$CADDY_MAIN" --adapter caddyfile >/dev/null 2>&1; then
        cp -a "$CADDY_MAIN.avant-$APP-$stamp" "$CADDY_MAIN"
        if [ -f "$CADDY_SITE.avant-$stamp" ]; then cp -a "$CADDY_SITE.avant-$stamp" "$CADDY_SITE"; else rm -f "$CADDY_SITE"; fi
        fail "la configuration Caddy obtenue est invalide (un des domaines est peut-être déjà configuré, par exemple pour la plateforme) : tout a été remis comme avant, rien n'a été rechargé."
      fi
      systemctl reload caddy ;;   # rechargement à chaud : la plateforme n'est pas interrompue
    nginx)
      [ -f "$NGINX_SITE" ] && cp -a "$NGINX_SITE" "$NGINX_SITE.avant-$stamp"
      nginx_block "$hosts" "$port" > "$NGINX_SITE"
      ln -sf "$NGINX_SITE" "$NGINX_LINK"
      if ! nginx -t >/dev/null 2>&1; then
        if [ -f "$NGINX_SITE.avant-$stamp" ]; then cp -a "$NGINX_SITE.avant-$stamp" "$NGINX_SITE"; else rm -f "$NGINX_SITE" "$NGINX_LINK"; fi
        fail "la configuration nginx obtenue est invalide (un des domaines est peut-être déjà configuré) : tout a été remis comme avant, rien n'a été rechargé."
      fi
      systemctl reload nginx
      local email
      email=$(conf_get LETSENCRYPT_EMAIL)
      if [ -z "$email" ]; then
        read -r -p "E-mail pour les alertes du certificat HTTPS (Let's Encrypt) : " email
        conf_set LETSENCRYPT_EMAIL "$email"
      fi
      local args=() h
      for h in ${hosts//,/ }; do args+=(-d "$h"); done
      certbot --nginx --non-interactive --agree-tos --redirect -m "$email" "${args[@]}" \
        || warn "certificat HTTPS non obtenu : vérifiez que le DNS pointe vers ce serveur, puis relancez ce script."
      ;;
    *) fail "mode de serveur web inconnu : $mode" ;;
  esac
}

# Vérifie que chaque domaine pointe vers ce serveur (sinon le certificat HTTPS échouera).
check_dns() {
  local hosts=$1 ip h resolved
  ip=$(curl -4 -s --max-time 5 https://api.ipify.org 2>/dev/null || true)
  [ -n "$ip" ] || ip=$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if ($i=="src") print $(i+1)}')
  for h in ${hosts//,/ }; do
    resolved=$({ getent ahostsv4 "$h" || true; } | awk 'NR==1{print $1}')
    if [ "$resolved" != "$ip" ]; then
      warn "$h pointe vers « ${resolved:-rien} » et non vers ce serveur ($ip). Corrigez l'enregistrement DNS A, puis relancez."
    fi
  done
}
