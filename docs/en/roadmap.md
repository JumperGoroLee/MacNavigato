# Roadmap — MacNavigato

[🇫🇷 Français](../feuille-de-route.md) · [🇬🇧 English](../en/roadmap.md) · [🇳🇱 Nederlands](../nl/roadmap.md) · [🇸🇦 العربية](../ar/roadmap.md)

## v0.1.0 — Foundation (complete)
- [x] Project identity and repository structure
- [x] Security data generator/verifier (Chrome Root Store v46 + CT v105.2)
- [x] Ed25519 signature + C++ reference implementation (`src/updater/`)
- [x] Anchor injection patch + Chrome Certificate Verifier backport guide
- [x] bootstrap / build / package / verify / make_release scripts
- [x] Daily security CI, build/release and GitHub Pages deployment
- [x] FR / EN / NL / AR static download site + unit tests

## v0.2.0 — First binary release (requires a macOS host)
- [ ] Build on a macOS 11 VM + Xcode 12.4 via `blueboxd/chromium-legacy`
- [ ] Run `badssl_matrix.json` on a real 10.11.6 VM
- [ ] Sign with `Developer ID Application` / `Developer ID Installer`
- [ ] Publish `v0.2.0` on GitHub Releases + `.pkg.sha256`

## v0.3.0 — Hardening
- [ ] Complete backport of Chrome Certificate Verifier (M108+) replacing the fallback
- [ ] CRLSet via component updater + HSTS preload refresh
- [ ] Runtime signed update mechanism integration (`update-payload.bin`)

## v1.0.0 — Long-term stability
- [ ] Automated rebase onto maintained legacy branches + 10.11.6 regression CI
- [ ] Validated 10.9 / 10.10 support in VMs
- [ ] Documentation for signing key maintenance and rotation
