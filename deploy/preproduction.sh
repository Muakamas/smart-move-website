#!/usr/bin/env bash
# Active ou retire le mot de passe de préproduction.
#   sudo bash preproduction.sh on    # site protégé, non indexé (nouveau mot de passe affiché)
#   sudo bash preproduction.sh off   # site ouvert au public et visible par Google
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
set -E
trap 'fail "arrêt inattendu (ligne $LINENO : $BASH_COMMAND). Rien n'"'"'est perdu : envoyez ce message à l'"'"'équipe technique, corrigez puis relancez."' ERR
need_root
case ${1:-} in
  on)
    PW=$("$VENV/bin/python" -c "import secrets; print(secrets.token_urlsafe(12))")
    set_env SM_PREVIEW_PASSWORD "$PW"
    systemctl restart $APP
    echo "Préproduction activée. Identifiant : smartmove — mot de passe : $PW" ;;
  off)
    set_env SM_PREVIEW_PASSWORD ""
    systemctl restart $APP
    echo "Le site est maintenant OUVERT AU PUBLIC et indexable par les moteurs de recherche." ;;
  *) fail "usage : preproduction.sh on|off" ;;
esac
