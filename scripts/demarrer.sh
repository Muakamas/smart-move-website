#!/usr/bin/env bash
# Démarre le site SMART MOVE en local (macOS / Linux).
#   ./scripts/demarrer.sh          installe si besoin, puis lance le site
#   ./scripts/demarrer.sh --demo   ajoute des données de démonstration
set -euo pipefail
cd "$(dirname "$0")/.."

PY=$(command -v python3 || command -v python || true)
[ -z "$PY" ] && { echo "Python 3.10 ou plus récent est requis : https://www.python.org/downloads/"; exit 1; }
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || { echo "Python 3.10 ou plus récent est requis (version trouvée : $("$PY" --version))."; exit 1; }

if [ ! -d .venv ]; then
  echo "→ Création de l'environnement Python (.venv)…"
  "$PY" -m venv .venv
fi
VPY=.venv/bin/python
echo "→ Installation des dépendances…"
"$VPY" -m pip install --quiet --upgrade pip
"$VPY" -m pip install --quiet -r requirements.txt

[ -f .env ] || { echo "SM_DEBUG=1" > .env; echo "→ Fichier .env créé (mode développement)."; }

echo "→ Préparation de la base et du contenu…"
"$VPY" manage.py migrate --verbosity 0
"$VPY" manage.py load_site_content
"$VPY" manage.py setup_roles

if ! "$VPY" manage.py shell -c "from django.contrib.auth.models import User; import sys; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 1)" >/dev/null 2>&1; then
  echo "→ Création de votre compte administrateur (mot de passe de 12 caractères minimum) :"
  "$VPY" manage.py createsuperuser
fi

if [ "${1:-}" = "--demo" ]; then "$VPY" manage.py load_demo_data; fi

ADMIN=$(grep -E '^SM_ADMIN_PATH=' .env 2>/dev/null | cut -d= -f2 || true)
echo
echo "  Site            : http://127.0.0.1:8000/"
echo "  Administration  : http://127.0.0.1:8000/${ADMIN:-gestion/}"
echo "  Arrêter         : Ctrl+C"
echo
exec "$VPY" manage.py runserver 127.0.0.1:8000
