# Changelog — MacNavigato

## 0.1.0 — 2026-12-27 (fondation du projet)

- Création du dépôt et de l'identité **MacNavigato** (`org.macnavigato.browser`).
- Générateur `scripts/update_security_data.py` : extraction et vérification du
  **Chrome Root Store** + de la **liste CT v3**, production de `roots.pem`,
  `roots.json` et `manifest.json` avec empreintes SHA-256.
- Vérificateur `scripts/verify_security_data.py` et signature des manifestes
  (`scripts/sign_update.py`, Ed25519).
- Implémentation C++ de référence du chargeur d'ancres et du vérificateur de
  signature BoringSSL (`src/updater/`).
- Correctif d'intégration pour `ssl_platform_verifier_mac.cc` + guide de
  backport du Chrome Certificate Verifier (`patches/`).
- Scripts `bootstrap.sh`, `build.sh`, `package.sh`, `verify.sh`, `make_release.py`.
- CI GitHub Actions : rafraîchissement quotidien des données de sécurité,
  build/release `.pkg`, déploiement du site GitHub Pages.
- Site **GitHub Pages** (`site/`) : page d'accueil, téléchargement dynamique
  depuis GitHub Releases, test de compatibilité macOS, vérification SHA-256.
