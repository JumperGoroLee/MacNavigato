#!/usr/bin/env bash
# Prépare un checkout Chromium legacy + depot_tools + application des patches MacNavigato.
# Usage : ./scripts/bootstrap.sh
set -euo pipefail
source "$(dirname "$0")/common.sh"
require_macos

log "Vérification de l'hôte macOS : $(sw_vers -productVersion) ($(uname -m))"
[[ "$(uname -m)" == "x86_64" ]] || warn "Architecture non-x86_64 : les cibles 10.11 exigence x86_64"

if [[ ! -d "${DEPOT_TOOLS}" ]]; then
  log "Installation de depot_tools dans ${DEPOT_TOOLS}"
  mkdir -p "$(dirname "${DEPOT_TOOLS}")"
  git clone --depth=1 https://chromium.googlesource.com/chromium/tools/depot_tools.git "${DEPOT_TOOLS}"
fi
export PATH="${DEPOT_TOOLS}:${PATH}"

if [[ ! -d "${CHROMIUM_SRC}/.git" ]]; then
  log "Clonage du fork Chromium legacy (branche ${CHROMIUM_BRANCH})"
  mkdir -p "${CHROMIUM_ROOT}"
  git clone --branch "${CHROMIUM_BRANCH}" --depth=1 "${CHROMIUM_REPO}" "${CHROMIUM_SRC}"
fi

# Configuration gclient minimal pour le fork
cat > "${CHROMIUM_ROOT}/.gclient" <<EOF
solutions = [
  {
    "name": "src",
    "url": "${CHROMIUM_REPO}@${CHROMIUM_BRANCH}",
    "managed": False,
    "custom_deps": {},
    "custom_vars": {},
  },
]
target_os = ["mac"]
EOF

log "gclient sync (peut durer plusieurs dizaines de minutes)…"
(cd "${CHROMIUM_ROOT}" && gclient sync --with_branch_heads --jobs 8)

log "Copie de l'identité MacNavigato dans le checkout"
install -m 644 "${MACNAVIGATO_ROOT}/branding/Info.plist.template" \
  "${CHROMIUM_SRC}/chrome/app/Info.plist"
mkdir -p "${CHROMIUM_SRC}/chrome/app/theme/macnavigato"
install -m 644 "${MACNAVIGATO_ROOT}/branding/config.gni" \
  "${CHROMIUM_SRC}/build/config/macnavigato.gni"

for patch in "${MACNAVIGATO_ROOT}"/patches/*.patch; do
  [[ -e "${patch}" ]] || continue
  log "Application de ${patch##*/}"
  (cd "${CHROMIUM_SRC}" && git apply --3way --check "${patch}" 2>/dev/null \
    && git apply --3way "${patch}" \
    || warn "Patch ${patch##*/} déjà appliqué ou conflictuel : vérifier manuellement")
done

log "Bootstrap terminé. Vérifier les patches puis lancer ./scripts/build.sh"
