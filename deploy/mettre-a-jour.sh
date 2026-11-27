#!/usr/bin/env bash
# Met à jour le site sur le serveur : sauvegarde, code, dépendances, base, fichiers statiques, redémarrage.
#   sudo bash mettre-a-jour.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
# shellcheck source=lib.sh
. "$HERE/lib.sh"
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
info "Redémarrage"; systemctl restart $APP
sleep 2; systemctl is-active --quiet $APP && echo "Site mis à jour et en marche." || fail "le site ne redémarre pas : journalctl -u $APP -n 50"
