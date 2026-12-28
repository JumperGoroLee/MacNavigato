# Feuille de route — MacNavigato

[🇫🇷 Français](feuille-de-route.md) · [🇬🇧 English](en/roadmap.md) · [🇳🇱 Nederlands](nl/roadmap.md) · [🇸🇦 العربية](ar/roadmap.md)

## v0.1.0 — Fondation (terminée)
- [x] Identité et structure du dépôt
- [x] Générateur/vérificateur de données de sécurité (Chrome Root Store v46 + CT v105.2)
- [x] Signature Ed25519 + implémentation C++ de référence (`src/updater/`)
- [x] Patch d'injection d'ancres + guide de backport Chrome Certificate Verifier
- [x] Scripts bootstrap / build / package / verify / make_release
- [x] CI sécurité quotidienne, build/release et GitHub Pages
- [x] Site statique de téléchargement FR / EN / NL / AR + tests unitaires

## v0.2.0 — Première release binaire (nécessite hôte macOS)
- [ ] Compilation sur VM macOS 11 + Xcode 12.4 via `blueboxd/chromium-legacy`
- [ ] Tests `badssl_matrix.json` sur VM 10.11.6 réelle
- [ ] Signature `Developer ID Application` / `Developer ID Installer`
- [ ] Publication `v0.2.0` sur GitHub Releases + `.pkg.sha256`

## v0.3.0 — Durcissement
- [ ] Backport complet du Chrome Certificate Verifier (M108+) en remplacement du repli
- [ ] CRLSet via component updater + rafraîchissement HSTS preload
- [ ] Intégration du mécanisme de mise à jour runtime signée (`update-payload.bin`)

## v1.0.0 — Stabilité long terme
- [ ] Rebase automatisé sur les branches legacy du fork + CI de régression 10.11.6
- [ ] Support 10.9 / 10.10 validé en VM
- [ ] Documentation de maintenance de la clé de signature et rotation
