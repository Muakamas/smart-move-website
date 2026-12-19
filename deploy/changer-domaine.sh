#!/usr/bin/env bash
# Change les adresses du site (après avoir pointé le DNS vers ce serveur).
# Le premier domaine est l'adresse officielle ; les autres y sont redirigés.
#   sudo bash changer-domaine.sh smartmovecongo.com www.smartmovecongo.com
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
set -E
trap 'fail "arrêt inattendu (ligne $LINENO : $BASH_COMMAND). Rien n'"'"'est perdu : envoyez ce message à l'"'"'équipe technique, corrigez puis relancez."' ERR
need_root
[ $# -ge 1 ] || fail "usage : changer-domaine.sh domaine-officiel [autres-domaines…]"
MODE=$(conf_get WEB_MODE); PORT=$(conf_get PORT)
[ -n "$MODE" ] && [ -n "$PORT" ] || fail "site non installé (lancez d'abord installer-serveur.sh)."
HOSTS=$(IFS=,; echo "$*")
check_dns "$HOSTS"
set_env SM_ALLOWED_HOSTS "$HOSTS"
set_env SM_CSRF_TRUSTED_ORIGINS "$(for d in "$@"; do printf 'https://%s,' "$d"; done | sed 's/,$//')"
set_env SM_CANONICAL_HOST "$1"
configure_web "$MODE" "$HOSTS" "$1" "$PORT"
systemctl restart $APP
echo "Site configuré : adresse officielle https://$1 (certificats HTTPS automatiques)."
