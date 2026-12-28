# Build guide — MacNavigato

[🇫🇷 Français](../build.md) · [🇬🇧 English](../en/build.md) · [🇳🇱 Nederlands](../nl/bouwen.md) · [🇸🇦 العربية](../ar/build.md)

## 1. Prerequisites (macOS host mandatory)

| Item | Recommendation | Why |
|---|---|---|
| Host macOS | 10.15 Catalina or 11 Big Sur (dedicated VM) | Recent Xcode versions no longer target 10.11 cleanly |
| Xcode | 11.7 / 12.4 (`xcode-select -p`) | Last tools able to set `MACOSX_DEPLOYMENT_TARGET=10.11` with compatible libc++ |
| `depot_tools` | Installed by `scripts/bootstrap.sh` | `gclient`, `gn`, `ninja`, `fetch` |
| Disk space | ≥ 120 GB | Chromium checkout + build artifacts |
| RAM | ≥ 16 GB (32 GB recommended) | Heavy C++ compilation |
| Certificates | `Developer ID Application` + `Developer ID Installer` | Signing the `.app` and `.pkg` |
| Python | 3.8+ with `cryptography` | Generating and signing security data |

> ⚠️ A Windows or Linux host **cannot** produce the `.pkg`: `pkgbuild`, `productbuild`, `codesign`, `productsign` and the macOS SDK are required. This repository does provide all scripts, patches, security data and the download site.

## 2. Bootstrap

```bash
pip3 install -r requirements.txt
./scripts/bootstrap.sh
```

This script:
1. installs `depot_tools` into `.depot_tools/`;
2. clones `blueboxd/chromium-legacy` (`master.lion` branch by default, override with `CHROMIUM_BRANCH=...`);
3. generates `.gclient` and runs `gclient sync`;
4. copies `branding/Info.plist.template` and `branding/config.gni`;
5. applies patches from `patches/` with `git apply --3way`.

Useful environment variables: `CHROMIUM_ROOT`, `CHROMIUM_SRC`, `CHROMIUM_BRANCH`, `CHROMIUM_REPO`, `DEPOT_TOOLS`.

## 3. Security data

```bash
python3 scripts/update_security_data.py
python3 scripts/verify_security_data.py
```

Outputs in `data/security/`:
- `roots.pem`: **Chrome Root Store** (v46, 95 roots as of 2026-12-27);
- `roots.json`: metadata (subject, validity, `crs_root_id`, EV OIDs);
- `ct_log_list.json`: v3 Certificate Transparency log list;
- `manifest.json`: SHA-256 fingerprints and `canonical_payload_sha256`, signed in CI.

Add `--include-hsts` to embed the HSTS preload list (~11 MB, not versioned by default).
Add `--key /path/outside/repo/update_signing_key.pem` to sign locally.

## 4. Compilation

```bash
./scripts/build.sh                 # 10.11 target (default)
./scripts/build.sh --target=10.10  # 10.10 Yosemite target
```

Generated `args.gn` in `out/MacNavigato/args.gn`:
`target_os="mac"`, `target_cpu="x64"`, `mac_deployment_target="10.11"`,
`is_official_build=true`, `enable_certificate_transparency=true`, `enable_crlset=true`.

## 5. Icon, packaging and verification

```bash
python3 branding/generate_icns.py
./scripts/package.sh \
  --app-sign "Developer ID Application: Your Name (TEAMID)" \
  --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

The `.pkg` and its `.sha256` are written to `dist/`.

## 6. Preparing the release

```bash
python3 scripts/make_release.py \
  --pkg dist/MacNavigato-0.1.0.pkg \
  --tag v0.1.0 \
  --key /path/outside/repo/update_signing_key.pem \
  --update-payload
```

Then publish on GitHub Releases (see `docs/publish.md`). The GitHub Pages site automatically detects the new `.pkg`.

## 7. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `ld: symbol not found ...` when launching on 10.11 | Post-10.11 API linked | Check `otool -l` / `LC_VERSION_MIN_MACOSX` via `verify.sh` |
| `NET::ERR_CERT_AUTHORITY_INVALID` on letsencrypt.org | Patches not applied | Check `git apply --3way` in `bootstrap.sh` and presence of `roots.pem` |
| `Invalid Ed25519 signature` | Compiled public key ≠ signing key | Regenerate `src/updater/signing_public_key.h` from the CI secret's public key |
| `gclient sync` fails | `depot_tools` off PATH | `export PATH="$PWD/.depot_tools:$PATH"` |
| `.pkg` rejected at install | Missing signature or OS range | `pkgutil --check-signature`, check `branding/distribution.xml` |
