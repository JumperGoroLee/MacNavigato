#!/usr/bin/env bash
# Compile MacNavigato avec GN/Ninja et embarque les données de sécurité vérifiées.
# Usage : ./scripts/build.sh [--target=10.10]
set -euo pipefail
source "$(dirname "$0")/common.sh"
require_macos
export PATH="${DEPOT_TOOLS}:${PATH}"

for arg in "$@"; do
  case "${arg}" in
    --target=*) MAC_DEPLOYMENT_TARGET="${arg#*=}" ;;
  esac
done

[[ -d "${CHROMIUM_SRC}/.git" ]] || die "Checkout Chromium absent : lancer ./scripts/bootstrap.sh"
command -v gn >/dev/null || die "gn introuvable : ajouter depot_tools au PATH"
command -v ninja >/dev/null || die "ninja introuvable : ajouter depot_tools au PATH"

PY="$(python_bin)"
log "Rafraîchissement et vérification des données de sécurité"
"${PY}" "${MACNAVIGATO_ROOT}/scripts/update_security_data.py"
"${PY}" "${MACNAVIGATO_ROOT}/scripts/verify_security_data.py"

RESOURCE_DIR="${CHROMIUM_SRC}/chrome/app/macnavigato_security"
mkdir -p "${RESOURCE_DIR}"
cp "${MACNAVIGATO_ROOT}/data/security/roots.pem" \
   "${MACNAVIGATO_ROOT}/data/security/roots.json" \
   "${MACNAVIGATO_ROOT}/data/security/ct_log_list.json" \
   "${MACNAVIGATO_ROOT}/data/security/manifest.json" "${RESOURCE_DIR}/"

log "Génération de args.gn (cible macOS ${MAC_DEPLOYMENT_TARGET}, x86_64)"
mkdir -p "${OUT_DIR}"
cat > "${OUT_DIR}/args.gn" <<EOF
# Généré par scripts/build.sh — ne pas éditer à la main
target_os = "mac"
target_cpu = "x64"
mac_deployment_target = "${MAC_DEPLOYMENT_TARGET}"
is_official_build = true
is_debug = false
enable_nacl = false
enable_pgo_generate = false
use_official_google_api_keys = false
google_api_key = ""
google_default_client_id = ""
google_default_client_secret = ""
chromium_branding = "MacNavigato"
macnavigato_bundle_id = "${BUNDLE_ID}"
# BoringSSL fournit TLS 1.3 ; le vérificateur macOS utilise les racines embarquées
enable_certificate_transparency = true
enable_crlset = true
EOF

(cd "${CHROMIUM_SRC}" && gn gen "${OUT_DIR}" && ninja -C "${OUT_DIR}" chrome)

APP="${OUT_DIR}/MacNavigato.app"
if [[ -d "${CHROMIUM_SRC}/out/Release/Chromium.app" && ! -d "${APP}" ]]; then
  mv "${CHROMIUM_SRC}/out/Release/Chromium.app" "${APP}"
fi
[[ -d "${APP}" ]] || die "Bundle .app introuvable après compilation"
log "Build terminé : ${APP}"
