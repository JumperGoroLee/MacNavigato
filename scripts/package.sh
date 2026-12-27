#!/usr/bin/env bash
# Empaquette MacNavigato.app en .pkg signé pour macOS 10.11.6 et inférieurs.
# Usage : ./scripts/package.sh --sign "Developer ID Installer: Nom (TEAMID)" [--app-sign "Developer ID Application: ..."]
set -euo pipefail
source "$(dirname "$0")/common.sh"
require_macos

APP_SIGN=""
PKG_SIGN=""
for ((i=1; i<=$#; i++)); do
  j=$((i+1))
  case "${!i}" in
    --sign) PKG_SIGN="${!j}" ;;
    --app-sign) APP_SIGN="${!j}" ;;
  esac
done

APP="${OUT_DIR}/${PRODUCT_NAME}.app"
[[ -d "${APP}" ]] || die "Bundle introuvable : ${APP} (lancer ./scripts/build.sh first)"
mkdir -p "${DIST_DIR}"
PKG_UNSIGNED="${DIST_DIR}/${PRODUCT_NAME}-${VERSION}-unsigned.pkg"
PKG_FINAL="${DIST_DIR}/${PRODUCT_NAME}-${VERSION}.pkg"

# Métadonnées du bundle
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier ${BUNDLE_ID}" "${APP}/Contents/Info.plist" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString ${VERSION}" "${APP}/Contents/Info.plist" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Set :LSMinimumSystemVersion ${MAC_DEPLOYMENT_TARGET}" "${APP}/Contents/Info.plist" 2>/dev/null || true

if [[ -n "${APP_SIGN}" ]]; then
  log "Signature de l'application : ${APP_SIGN}"
  codesign --force --deep --options runtime --sign "${APP_SIGN}" "${APP}"
fi

log "Création du composant pkg"
pkgbuild --root "${APP}" \
  --identifier "${BUNDLE_ID}" \
  --version "${VERSION}" \
  --install-location "/Applications/${PRODUCT_NAME}.app" \
  --scripts "${MACNAVIGATO_ROOT}/branding/scripts" \
  "${PKG_UNSIGNED}"

log "Création du paquet de distribution avec contrôle de version macOS"
productbuild --distribution "${MACNAVIGATO_ROOT}/branding/distribution.xml" \
  --package-path "${DIST_DIR}" \
  --resources "${MACNAVIGATO_ROOT}/branding/resources" \
  "${PKG_UNSIGNED}.tmp.pkg"
mv "${PKG_UNSIGNED}.tmp.pkg" "${PKG_FINAL}"
rm -f "${PKG_UNSIGNED}"

if [[ -n "${PKG_SIGN}" ]]; then
  log "Signature de l'installateur : ${PKG_SIGN}"
  productsign --sign "${PKG_SIGN}" "${PKG_FINAL}" "${PKG_FINAL}.signed.pkg"
  mv "${PKG_FINAL}.signed.pkg" "${PKG_FINAL}"
fi

shasum -a 256 "${PKG_FINAL}" > "${PKG_FINAL}.sha256"
log "Livré : ${PKG_FINAL}"
cat "${PKG_FINAL}.sha256"
log "Vérifier avec : pkgutil --check-signature '${PKG_FINAL}'"
