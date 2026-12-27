#!/usr/bin/env bash
# Variables partagées par les scripts macOS de MacNavigato.
set -euo pipefail

MACNAVIGATO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PRODUCT_NAME="MacNavigato"
BUNDLE_ID="org.macnavigato.browser"
MAC_DEPLOYMENT_TARGET="${MAC_DEPLOYMENT_TARGET:-10.11}"
CHROMIUM_ROOT="${CHROMIUM_ROOT:-${MACNAVIGATO_ROOT}/.chromium}"
CHROMIUM_SRC="${CHROMIUM_SRC:-${CHROMIUM_ROOT}/src}"
DEPOT_TOOLS="${DEPOT_TOOLS:-${MACNAVIGATO_ROOT}/.depot_tools}"
OUT_DIR="${OUT_DIR:-${MACNAVIGATO_ROOT}/out/${PRODUCT_NAME}}"
DIST_DIR="${DIST_DIR:-${MACNAVIGATO_ROOT}/dist}"
VERSION="${MACNAVIGATO_VERSION:-0.1.0}"
CHROMIUM_BRANCH="${CHROMIUM_BRANCH:-master.lion}"
CHROMIUM_REPO="${CHROMIUM_REPO:-https://github.com/blueboxd/chromium-legacy.git}"

log()  { printf '\033[1;34m[MacNavigato]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[MacNavigato] AVERTISSEMENT\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m[MacNavigato] ERREUR\033[0m %s\n' "$*" >&2; exit 1; }

require_macos() {
  [[ "$(uname -s)" == "Darwin" ]] || die "Ce script doit être exécuté sur macOS."
}

python_bin() {
  if command -v python3 >/dev/null 2>&1; then echo python3; else die "python3 introuvable"; fi
}
