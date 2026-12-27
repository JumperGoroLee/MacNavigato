#!/usr/bin/env bash
# OPTIONNEL : installe les racines récentes dans le Keychain système de 10.11.6
# pour corriger aussi Safari et les autres applications qui dépendent du système.
# MacNavigato n'en a PAS besoin (il utilise son propre magasin embarqué).
#
# Usage : sudo ./scripts/install_roots_10_11.sh [--uninstall]
set -euo pipefail
source "$(dirname "$0")/common.sh"
require_macos

KEYCHAIN="/Library/Keychains/System.keychain"
TAG="macnavigato-root"
ROOTS="${MACNAVIGATO_ROOT}/data/security/roots.pem"
BACKUP="${MACNAVIGATO_ROOT}/data/security/keychain-backup.plist"

if [[ "${1:-}" == "--uninstall" ]]; then
  log "Suppression des racines ajoutées par MacNavigato"
  security dump-trust-settings -d | grep -l "${TAG}" >/dev/null 2>&1 || true
  if [[ -f "${BACKUP}" ]]; then
    security trust-settings-import -d "${BACKUP}"
    log "Réglages de confiance restaurés depuis ${BACKUP}"
  else
    warn "Sauvegarde absente : supprimer manuellement les certificats marqués '${TAG}' dans Trousseaux d'accès"
  fi
  exit 0
fi

[[ "${EUID}" -eq 0 ]] || die "Exécuter avec sudo"
[[ -f "${ROOTS}" ]] || die "roots.pem absent : lancer python scripts/update_security_data.py"

log "Sauvegarde des réglages de confiance système -> ${BACKUP}"
security trust-settings-export -d "${BACKUP}"

TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT
python3 - "${ROOTS}" "${TMP}" <<'PY'
import sys, re
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding='ascii')
out = Path(sys.argv[2])
blocks = re.findall(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----', text, re.DOTALL)
for i, b in enumerate(blocks):
    (out / f'root_{i:03d}.pem').write_text(b + '\n', encoding='ascii')
print(f'{len(blocks)} certificats extraits')
PY

count=0
for f in "${TMP}"/root_*.pem; do
  if security add-trusted-cert -d -r trustRoot -k "${KEYCHAIN}" -p ssl "${f}" 2>/dev/null; then
    count=$((count+1))
  fi
done
log "${count} racines installées dans ${KEYCHAIN} (pour Safari / apps système)"
log "Pour annuler : sudo $0 --uninstall"
