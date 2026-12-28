# MacNavigato

[🇫🇷 Français](README.md) · [🇬🇧 English](README.en.md) · [🇳🇱 Nederlands](README.nl.md) · [🇸🇦 العربية](README.ar.md)

> MacNavigato is een op Chromium gebaseerde browser, geleverd als ondertekend `.pkg` voor macOS 10.11.6 El Capitan en ouder.
> Hij bevat de Chrome Root Store en de lijst met Certificate Transparency-logboeken, geverifieerd en bijgewerkt via ondertekende updates, waarmee de bevroren systeemrootopslag wordt vervangen terwijl certificaten uit de Sleutelhanger van gebruiker en bedrijf behouden blijven.

---

## Waarom dit project?

Op macOS 10.11.6 is de systeemrootopslag sinds 2015 bevroren. Recente roots (**ISRG Root X1/X2** van Let's Encrypt, **Google Trust Services**, **Amazon Trust Services**, recente **Sectigo/UserTrust**, **DigiCert/GlobalSign**…) ontbreken: Safari en oudere Chrome-versies falen met `NET::ERR_CERT_AUTHORITY_INVALID` op een groot deel van het web.

Chromium heeft de ondersteuning voor 10.11/10.12 officieel beëindigd in **M104**. MacNavigato bouwt daarom op:

1. Een **onderhouden legacy Chromium-basis** (`blueboxd/chromium-legacy`, compatibel met 10.7 → 10.14);
2. De **Chrome Root Store** en **Chrome Certificate Verifier** (overgezet vanaf M108+), of als terugval het injecteren van vertrouwensroots via `SecTrustSetAnchorCertificates` in de macOS-verifieerder;
3. **BoringSSL** voor de handshake (TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305), onafhankelijk van de beperkte TLS van `Security.framework` op 10.11;
4. **Ondertekende updates** van beveiligingsgegevens (roots, CRLSet, CT-logboeklijst, HSTS), geverifieerd door BoringSSL (`EVP_DigestVerify`), met atomische rollback.

> ⚠️ **Projectstatus**: deze repository bevat de volledige applicatiestructuur, bouw- en verpakkingsscripts, patches voor Chromium-integratie, een **echte en geverifieerde** set beveiligingsgegevens (Chrome Root Store + CT-lijst), een ondertekend updatemechanisme, GitHub Actions-CI en de **GitHub Pages**-site. Het `.pkg`-binaire moet worden gebouwd op een macOS-host met een Chromium-checkout en een `Developer ID Installer`-certificaat: de Chromium-broncode (~30 GB) en privésleutels worden bewust niet versiebeheerd.

## Downloaden

👉 **https://JumperGoroLee.github.io/MacNavigato/** (of de site ingesteld in `site/config.js`)

De GitHub Pages-site haalt automatisch het laatste `.pkg` op uit **GitHub Releases**, toont de SHA-256-controlesom, controleert de macOS-compatibiliteit en schakelt tussen **FR / EN / NL / عربي** (RTL).

Om een release te publiceren: `python scripts/make_release.py --pkg dist/MacNavigato-1.0.0.pkg --tag v1.0.0` gevolgd door `gh release create ...` (of de workflow `.github/workflows/build-release.yml`).

## Snel starten

```bash
# 1. Installeer Python-afhankelijkheden voor de beveiligingsscripts
pip install -r requirements.txt

# 2. Genereer / verifieer beveiligingsgegevens (Chrome Root Store + CT-lijst)
python scripts/update_security_data.py
python scripts/verify_security_data.py

# 3. Voer de tests uit
python -m unittest discover -s tests -v

# 4. Op een macOS-host met Xcode + depot_tools:
./scripts/bootstrap.sh
./scripts/build.sh
./scripts/package.sh --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

## Repository-indeling

| Map | Doel |
|---|---|
| `branding/` | MacNavigato-identiteit: `config.gni`, `Info.plist`, entitlements, SVG-pictogram + `.icns`-generator, installatieschermen in 4 talen |
| `scripts/` | Voorbereiden, GN/Ninja-bouw, genereren van beveiligingsgegevens, ondertekenen, `.pkg`-verpakking, release |
| `patches/` | Chromium-integratiepatches (macOS-verifieerder, overzetten Chrome Root Store) |
| `src/updater/` | C++-referentie-implementatie: laden van roots + BoringSSL-handtekeningcontrole |
| `data/security/` | **Echte gegevens**: `roots.pem`, `roots.json`, `ct_log_list.json`, ondertekend `manifest.json` |
| `tests/` | Python-unit-tests + `badssl.com`-validatiematrix |
| `.github/workflows/` | Dagelijkse beveiligings-CI, `.pkg`-bouw/release, GitHub Pages-implementatie |
| `docs/` | Technische documentatie in 4 talen (`docs/`, `docs/en/`, `docs/nl/`, `docs/ar/`): bouwen, certificaten, FAQ, roadmap, publiceren |
| `site/` | GitHub Pages-site in FR / EN / NL / AR (start, download, compatibiliteit, controlesommen) |

## Compatibiliteit

| macOS-versie | Status | Opmerkingen |
|---|---|---|
| 10.11.6 El Capitan (15G22010) | ✅ Hoofddoel | x86_64, getest op een aparte VM |
| 10.10.5 Yosemite | ✅ Ondersteund | `mac_deployment_target=10.10` |
| 10.9.5 Mavericks | ⚠️ Ondersteund met opties | Klassieke UI, GPU-compositing uitgeschakeld |
| 10.12 – 10.14 | ✅ Ondersteund door de fork | Geen prioriteitsdoel |
| 10.15+ | ❌ Buiten scope | Gebruik officiële Chrome / Chromium |

## Bekende beperkingen (transparant)

- De JS/web-engine blijft gebonden aan de Chromium-tak van de legacy-fork: sommige zeer recente sites kunnen ontbrekende API's vereisen.
- Widevine/DRM en WebAuthn/FIDO2 zijn gedeeltelijk beperkt op oude besturingssystemen (zie documentatie van de fork).
- Dekking van «toekomstige roots» hangt af van het **regelmatig publiceren van ondertekende updates**: zonder onderhoud veroudert elke rootopslag uiteindelijk.
- Apple-notarisatie is noch vereist noch van toepassing op 10.11.6; het `.pkg` is ondertekend met `Developer ID Installer`.

## Licentie

Eigen code: **BSD-3-Clause** (zie `LICENSE`). Onderdelen van derden: Chromium (BSD), BoringSSL (ISC/OpenSSL), Chrome Root Store en Mozilla CA Bundle (MPL-2.0 / CC0 afhankelijk van de bron). Zie `docs/certificats.md` en `THIRD_PARTY_NOTICES.md`.

## Bijdragen

Zie `docs/build.md` voor de bouwketen en `SECURITY.md` om een kwetsbaarheid te melden. Bijdragen aan compatibiliteitspatches, 10.11.6-tests en beveiligingsscripts zijn welkom.
