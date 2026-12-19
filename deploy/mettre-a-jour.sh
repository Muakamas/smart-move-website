#!/usr/bin/env bash
# Met à jour le site : sauvegarde, code, dépendances, base, fichiers statiques, redémarrage.
# Ne touche ni à la plateforme ni à la configuration du serveur web.
#   sudo bash mettre-a-jour.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
set -E
trap 'fail "arrêt inattendu (ligne $LINENO : $BASH_COMMAND). Rien n'"'"'est perdu : envoyez ce message à l'"'"'équipe technique, corrigez puis relancez."' ERR
need_root
info "Sauvegarde avant mise à jour"; /etc/cron.daily/$APP-sauvegarde
info "Code"; (cd "$REPO" && as_app git pull --ff-only)
info "Dépendances"; as_app "$VENV/bin/pip" install --quiet -r "$SITE/requirements.txt"
info "Base et contenus"
manage migrate --noinput
manage load_site_content
manage setup_roles
manage collectstatic --noinput -v 0
manage check --deploy --fail-level ERROR
info "Redémarrage du site"; systemctl restart $APP
sleep 2
systemctl is-active --quiet $APP || fail "le site ne redémarre pas : journalctl -u $APP -n 50"
echo "Site mis à jour et en marche."
