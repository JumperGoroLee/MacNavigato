# Roadmap — MacNavigato

[🇫🇷 Français](../feuille-de-route.md) · [🇬🇧 English](../en/roadmap.md) · [🇳🇱 Nederlands](roadmap.md) · [🇸🇦 العربية](../ar/roadmap.md)

## v0.1.0 — Basis (afgerond)
- [x] Projectidentiteit en repositorystructuur
- [x] Generator/verifieerder voor beveiligingsgegevens (Chrome Root Store v46 + CT v105.2)
- [x] Ed25519-handtekening + C++-referentie-implementatie (`src/updater/`)
- [x] Patch voor rootinjectie + handleiding voor overzetten Chrome Certificate Verifier
- [x] Scripts: bootstrap / build / package / verify / make_release
- [x] Dagelijkse beveiligings-CI, `.pkg`-bouw/release en GitHub Pages-implementatie
- [x] Statische downloadsite in FR / EN / NL / AR + unittests

## v0.2.0 — Eerste binaire release (vereist een macOS-host)
- [ ] Bouwen op een macOS 11-VM + Xcode 12.4 via `blueboxd/chromium-legacy`
- [ ] `badssl_matrix.json` uitvoeren op een echte 10.11.6-VM
- [ ] Ondertekenen met `Developer ID Application` / `Developer ID Installer`
- [ ] `v0.2.0` publiceren op GitHub Releases + `.pkg.sha256`

## v0.3.0 — Versterking
- [ ] Volledige overzetting van Chrome Certificate Verifier (M108+) ter vervanging van de terugval
- [ ] CRLSet via component updater + vernieuwen HSTS-preload
- [ ] Integratie van ondertekende runtime-update (`update-payload.bin`)

## v1.0.0 — Langetermijnstabiliteit
- [ ] Automatische rebase op onderhouden legacy-branches + regressie-CI op 10.11.6
- [ ] Gevalideerde ondersteuning voor 10.9 / 10.10 in VM's
- [ ] Documentatie voor onderhoud en rotatie van de ondertekensleutel
