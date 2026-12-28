# Guide de compilation — MacNavigato

[🇫🇷 Français](build.md) · [🇬🇧 English](en/build.md) · [🇳🇱 Nederlands](nl/bouwen.md) · [🇸🇦 العربية](ar/build.md)

## 1. Prérequis (hôte macOS impératif)

| Élément | Recommandation | Pourquoi |
|---|---|---|
| macOS hôte | 10.15 Catalina ou 11 Big Sur (VM dédiée) | Les Xcode récents ne ciblent plus proprement 10.11 |
| Xcode | 11.7 / 12.4 (`xcode-select -p`) | Derniers outils capables de `MACOSX_DEPLOYMENT_TARGET=10.11` avec libc++ compatible |
| `depot_tools` | Cloné par `scripts/bootstrap.sh` | `gclient`, `gn`, `ninja`, `fetch` |
| Espace disque | ≥ 120 Go | Checkout Chromium + artefacts de build |
| RAM | ≥ 16 Go (32 Go conseillé) | Compilation C++ lourde |
| Certificats | `Developer ID Application` + `Developer ID Installer` | Signature des `.app` et `.pkg` |
| Python | 3.8+ avec `cryptography` | Génération et signature des données de sécurité |

> ⚠️ Un hôte Windows ou Linux **ne peut pas** produire le `.pkg` : `pkgbuild`, `productbuild`,
> `codesign`, `productsign` et le SDK macOS sont requis. Ce dépôt fournit en revanche
> tous les scripts, patches, données de sécurité et le site de téléchargement.

## 2. Bootstrap

```bash
pip3 install -r requirements.txt
./scripts/bootstrap.sh
```

Ce script :
1. installe `depot_tools` dans `.depot_tools/` ;
2. clone `blueboxd/chromium-legacy` (branche `master.lion` par défaut, modifiable via
   `CHROMIUM_BRANCH=...`) ;
3. génère `.gclient` et lance `gclient sync` ;
4. copie `branding/Info.plist.template` et `branding/config.gni` ;
5. applique les patches de `patches/` avec `git apply --3way`.

Variables d'environnement utiles :
`CHROMIUM_ROOT`, `CHROMIUM_SRC`, `CHROMIUM_BRANCH`, `CHROMIUM_REPO`, `DEPOT_TOOLS`.

## 3. Données de sécurité

```bash
python3 scripts/update_security_data.py
python3 scripts/verify_security_data.py
```

Sorties dans `data/security/` :
- `roots.pem` : **Chrome Root Store** (version 46, 95 racines au 2026-12-27) ;
- `roots.json` : métadonnées (subject, validité, `crs_root_id`, EV OIDs) ;
- `ct_log_list.json` : liste v3 des journaux Certificate Transparency ;
- `manifest.json` : empreintes SHA-256 et `canonical_payload_sha256`, signé en CI.

Ajouter `--include-hsts` pour embarquer la liste HSTS preload (~11 Mo, non versionnée par défaut).
Ajouter `--key /chemin/hors-depot/update_signing_key.pem` pour signer localement.

## 4. Compilation

```bash
./scripts/build.sh                 # cible 10.11 (défaut)
./scripts/build.sh --target=10.10  # cible 10.10 Yosemite
```

`args.gn` généré dans `out/MacNavigato/args.gn` :
`target_os="mac"`, `target_cpu="x64"`, `mac_deployment_target="10.11"`,
`is_official_build=true`, `enable_certificate_transparency=true`, `enable_crlset=true`.

## 5. Icône, packaging et vérification

```bash
python3 branding/generate_icns.py
./scripts/package.sh \
  --app-sign "Developer ID Application: Votre Nom (TEAMID)" \
  --sign "Developer ID Installer: Votre Nom (TEAMID)"
./scripts/verify.sh
```

Le `.pkg` et son `.sha256` sont écrits dans `dist/`.

## 6. Préparation de la release

```bash
python3 scripts/make_release.py \
  --pkg dist/MacNavigato-0.1.0.pkg \
  --tag v0.1.0 \
  --key /chemin/hors-depot/update_signing_key.pem \
  --update-payload
```

Puis publier sur GitHub Releases (voir `docs/publier.md`). Le site GitHub Pages
détecte automatiquement le nouveau `.pkg`.

## 7. Dépannage

| Symptôme | Cause probable | Correction |
|---|---|---|
| `ld: symbol not found ...` au lancement sur 10.11 | API post-10.11 liée | Vérifier `otool -l` / `LC_VERSION_MIN_MACOSX` via `verify.sh` |
| `NET::ERR_CERT_AUTHORITY_INVALID` sur letsencrypt.org | Patches non appliqués | Vérifier `git apply --3way` dans `bootstrap.sh` et la présence de `roots.pem` |
| `Signature Ed25519 invalide` | Clé publique compilée ≠ clé de signature | Régénérer `src/updater/signing_public_key.h` depuis la publique du secret CI |
| `gclient sync` échoue | `depot_tools` hors PATH | `export PATH="$PWD/.depot_tools:$PATH"` |
| `.pkg` refusé à l'installation | Signature absente ou plage OS | `pkgutil --check-signature`, contrôler `branding/distribution.xml` |
