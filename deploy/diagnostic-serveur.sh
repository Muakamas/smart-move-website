#!/usr/bin/env bash
# Diagnostic EN LECTURE SEULE avant d'installer le site sur un serveur existant.
# Ne modifie rien et n'affiche aucun secret (ni mot de passe, ni clé, ni contenu de .env).
#   sudo bash diagnostic-serveur.sh
# Copiez-collez le résultat complet à l'équipe technique.
set -uo pipefail
section() { printf '\n===== %s =====\n' "$*"; }

section "Système"
. /etc/os-release 2>/dev/null && echo "$PRETTY_NAME"
echo "Mémoire : $(free -h | awk '/Mem:/{print $2" au total, "$7" disponibles"}')"
echo "Disque / : $(df -h / | awk 'NR==2{print $4" libres sur "$2}')"

section "Ports ouverts (services à l'écoute)"
ss -Hltnp 2>/dev/null | awk '{print $4, $6}' | sed 's/users:((//; s/,pid=[0-9]*,fd=[0-9]*//g; s/))//' | sort -u

section "Serveurs web"
for s in caddy nginx apache2 docker; do printf '%-8s : %s\n' "$s" "$(systemctl is-active "$s" 2>/dev/null || echo absent)"; done

section "Adresses déjà servies (noms de domaine uniquement)"
[ -f /etc/caddy/Caddyfile ] && { echo "[Caddy]"; grep -hE '^[^#[:space:]].*\{[[:space:]]*$' /etc/caddy/Caddyfile /etc/caddy/*.caddy 2>/dev/null | sed 's/[[:space:]]*{[[:space:]]*$//'; grep -h '^import' /etc/caddy/Caddyfile 2>/dev/null; }
[ -d /etc/nginx/sites-enabled ] && { echo "[nginx]"; grep -rh 'server_name' /etc/nginx/sites-enabled/ 2>/dev/null | sed 's/^[[:space:]]*//' | sort -u; }
if command -v docker >/dev/null 2>&1; then echo "[Docker]"; docker ps --format '{{.Names}}  {{.Ports}}' 2>/dev/null; fi

section "Pare-feu"
ufw status 2>/dev/null | head -15 || echo "ufw absent"

section "DNS de smartmovecongo.com"
echo "IP publique de ce serveur : $(curl -4 -s --max-time 5 https://api.ipify.org 2>/dev/null || echo inconnue)"
for h in smartmovecongo.com www.smartmovecongo.com app.smartmovecongo.com; do printf '%-26s -> %s\n' "$h" "$(getent ahostsv4 "$h" | awk 'NR==1{print $1}')"; done

section "Site SMART MOVE déjà installé ?"
[ -f /etc/smartmove-site.conf ] && cat /etc/smartmove-site.conf || echo "non"
id smartmove-site >/dev/null 2>&1 && echo "utilisateur smartmove-site : présent" || echo "utilisateur smartmove-site : absent"
[ -d /srv/smartmove-site ] && ls -la /srv/smartmove-site | head -10 || echo "/srv/smartmove-site : absent"
echo
echo "Fin du diagnostic (aucune modification effectuée)."
