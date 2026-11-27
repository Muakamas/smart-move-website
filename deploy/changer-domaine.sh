#!/usr/bin/env bash
# Passe le site sur un nouveau domaine (après avoir pointé le DNS vers ce serveur).
#   sudo bash changer-domaine.sh smartmove.cd [www.smartmove.cd]
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
need_root
[ $# -ge 1 ] || fail "usage : changer-domaine.sh domaine [autre-domaine]"
HOSTS=$(IFS=,; echo "$*")
ORIGINS=$(for d in "$@"; do printf 'https://%s,' "$d"; done | sed 's/,$//')
set_env SM_ALLOWED_HOSTS "$HOSTS"
set_env SM_CSRF_TRUSTED_ORIGINS "$ORIGINS"
write_caddyfile "$(IFS=,; echo "$*" | sed 's/,/, /g')"
systemctl restart $APP
systemctl reload caddy
echo "Site configuré pour : $*  (certificats HTTPS obtenus automatiquement)."
