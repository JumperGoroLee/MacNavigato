#!/usr/bin/env bash
# Vérifie la conformité macOS 10.11, la signature et les données de sécurité.
set -euo pipefail
source "$(dirname "$0")/common.sh"
require_macos

APP="${OUT_DIR}/${PRODUCT_NAME}.app"
PKG="$(find "${DIST_DIR}" -maxdepth 1 -name "${PRODUCT_NAME}-*.pkg" ! -name '*unsigned*' | sort | tail -n1 || true)"
PY="$(python_bin)"

log "1/5 Vérification des données de sécurité"
"${PY}" "${MACNAVIGATO_ROOT}/scripts/verify_security_data.py" --require-signature || \
  warn "Manifeste non signé : attendu en local, obligatoire en release CI"

if [[ -d "${APP}" ]]; then
  log "2/5 Vérification de la signature de l'application"
  codesign --verify --deep --strict --verbose=2 "${APP}"

  log "3/5 Contrôle de la version minimale du binaire principal"
  BIN="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "${APP}/Contents/Info.plist")"
  MAIN="${APP}/Contents/MacOS/${BIN}"
  MIN_VER="$(otool -l "${MAIN}" | awk '/LC_VERSION_MIN_MACOSX/{f=1} f&&/version /{print $2; exit}')"
  log "LC_VERSION_MIN_MACOSX = ${MIN_VER:-inconnu}"
  if [[ -n "${MIN_VER}" ]]; then
    python3 -c "
import sys
def v(s): return tuple(int(x) for x in s.split('.')[:3] + ['0']*(3-len(s.split('.'))))
assert v('${MIN_VER}') <= v('${MAC_DEPLOYMENT_TARGET}'), 'Deployment target trop récent'
"
  fi
  if otool -L "${MAIN}" | grep -qi 'libswift'; then
    die "Dépendance Swift détectée : incompatible avec 10.11"
  fi
else
  warn "Bundle .app absent : étapes 2/5 et 3/5 ignorées"
fi

if [[ -n "${PKG}" ]]; then
  log "4/5 Vérification de la signature du .pkg"
  pkgutil --check-signature "${PKG}"
  log "5/5 Contenu du .pkg"
  pkgutil --payload-files "${PKG}" | grep -E 'roots\.pem|manifest\.json|Info\.plist' | head -n 10
else
  warn "Aucun .pkg dans ${DIST_DIR} : étapes 4/5 et 5/5 ignorées"
fi

log "Contrôles terminés"
