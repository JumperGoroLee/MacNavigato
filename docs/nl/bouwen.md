# Bouwhandleiding — MacNavigato

[🇫🇷 Français](../build.md) · [🇬🇧 English](../en/build.md) · [🇳🇱 Nederlands](bouwen.md) · [🇸🇦 العربية](../ar/build.md)

## 1. Vereisten (macOS-host verplicht)

| Onderdeel | Aanbeveling | Waarom |
|---|---|---|
| Host-macOS | 10.15 Catalina of 11 Big Sur (aparte VM) | Recente Xcode-versies richten zich niet meer correct op 10.11 |
| Xcode | 11.7 / 12.4 (`xcode-select -p`) | Laatste tools die `MACOSX_DEPLOYMENT_TARGET=10.11` met compatibele libc++ ondersteunen |
| `depot_tools` | Geïnstalleerd door `scripts/bootstrap.sh` | `gclient`, `gn`, `ninja`, `fetch` |
| Schijfruimte | ≥ 120 GB | Chromium-checkout + bouwartifacten |
| Geheugen | ≥ 16 GB (32 GB aanbevolen) | Zware C++-compilatie |
| Certificaten | `Developer ID Application` + `Developer ID Installer` | Ondertekenen van `.app` en `.pkg` |
| Python | 3.8+ met `cryptography` | Genereren en ondertekenen van beveiligingsgegevens |

> ⚠️ Een Windows- of Linux-host **kan** het `.pkg` niet produceren: `pkgbuild`, `productbuild`, `codesign`, `productsign` en de macOS-SDK zijn vereist. Deze repository levert wel alle scripts, patches, beveiligingsgegevens en de downloadsite.

## 2. Voorbereiden (bootstrap)

```bash
pip3 install -r requirements.txt
./scripts/bootstrap.sh
```

Dit script:
1. installeert `depot_tools` in `.depot_tools/`;
2. kloont `blueboxd/chromium-legacy` (standaard branch `master.lion`, aanpasbaar via `CHROMIUM_BRANCH=...`);
3. genereert `.gclient` en voert `gclient sync` uit;
4. kopieert `branding/Info.plist.template` en `branding/config.gni`;
5. past de patches uit `patches/` toe met `git apply --3way`.

Nuttige omgevingsvariabelen: `CHROMIUM_ROOT`, `CHROMIUM_SRC`, `CHROMIUM_BRANCH`, `CHROMIUM_REPO`, `DEPOT_TOOLS`.

## 3. Beveiligingsgegevens

```bash
python3 scripts/update_security_data.py
python3 scripts/verify_security_data.py
```

Uitvoer in `data/security/`:
- `roots.pem`: **Chrome Root Store** (v46, 95 roots op 2026-12-27);
- `roots.json`: metadata (subject, geldigheid, `crs_root_id`, EV-OIDs);
- `ct_log_list.json`: v3-lijst met Certificate Transparency-logboeken;
- `manifest.json`: SHA-256-vingerafdrukken en `canonical_payload_sha256`, ondertekend in CI.

Voeg `--include-hsts` toe om de HSTS-preloadlijst mee te nemen (~11 MB, standaard niet versiebeheerd).
Voeg `--key /pad/buiten/repo/update_signing_key.pem` toe om lokaal te ondertekenen.

## 4. Compileren

```bash
./scripts/build.sh                 # doel 10.11 (standaard)
./scripts/build.sh --target=10.10  # doel 10.10 Yosemite
```

Gegenereerd `args.gn` in `out/MacNavigato/args.gn`:
`target_os="mac"`, `target_cpu="x64"`, `mac_deployment_target="10.11"`,
`is_official_build=true`, `enable_certificate_transparency=true`, `enable_crlset=true`.

## 5. Pictogram, verpakken en controleren

```bash
python3 branding/generate_icns.py
./scripts/package.sh \
  --app-sign "Developer ID Application: Your Name (TEAMID)" \
  --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

Het `.pkg` en het bijbehorende `.sha256` worden geschreven naar `dist/`.

## 6. Release voorbereiden

```bash
python3 scripts/make_release.py \
  --pkg dist/MacNavigato-0.1.0.pkg \
  --tag v0.1.0 \
  --key /pad/buiten/repo/update_signing_key.pem \
  --update-payload
```

Publiceer daarna op GitHub Releases (zie `docs/nl/publiceren.md`). De GitHub Pages-site detecteert het nieuwe `.pkg` automatisch.

## 7. Probleemoplossing

| Symptoom | Waarschijnlijke oorzaak | Oplossing |
|---|---|---|
| `ld: symbol not found ...` bij starten op 10.11 | API na 10.11 gekoppeld | Controleer `otool -l` / `LC_VERSION_MIN_MACOSX` via `verify.sh` |
| `NET::ERR_CERT_AUTHORITY_INVALID` op letsencrypt.org | Patches niet toegepast | Controleer `git apply --3way` in `bootstrap.sh` en aanwezigheid van `roots.pem` |
| `Signature Ed25519 invalide` | Gecompileerde publieke sleutel ≠ ondertekensleutel | Genereer `src/updater/signing_public_key.h` opnieuw uit de publieke CI-sleutel |
| `gclient sync` mislukt | `depot_tools` niet in PATH | `export PATH="$PWD/.depot_tools:$PATH"` |
| `.pkg` geweigerd bij installatie | Ontbrekende handtekening of OS-bereik | `pkgutil --check-signature`, controleer `branding/distribution.xml` |
