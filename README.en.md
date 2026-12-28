# MacNavigato

[🇫🇷 Français](README.md) · [🇬🇧 English](README.en.md) · [🇳🇱 Nederlands](README.nl.md) · [🇸🇦 العربية](README.ar.md)

> MacNavigato is a Chromium-based browser shipped as a signed `.pkg` for macOS 10.11.6 El Capitan and earlier.
> It bundles the Chrome Root Store and Certificate Transparency log list, verified and refreshed through signed updates, replacing the frozen system trust store while preserving user and enterprise Keychain certificates.

---

## Why this project?

On macOS 10.11.6, the system root store has been frozen since 2015. Recent roots (**ISRG Root X1/X2** from Let's Encrypt, **Google Trust Services**, **Amazon Trust Services**, recent **Sectigo/UserTrust**, **DigiCert/GlobalSign**…) are missing: Safari and older Chrome builds fail with `NET::ERR_CERT_AUTHORITY_INVALID` on a large part of the web.

Chromium officially dropped 10.11/10.12 support in **M104**. MacNavigato therefore builds on:

1. A **maintained legacy Chromium base** (`blueboxd/chromium-legacy`, compatible with 10.7 → 10.14);
2. The **Chrome Root Store** and **Chrome Certificate Verifier** (backported from M108+), or as a fallback, trust anchor injection via `SecTrustSetAnchorCertificates` in the macOS verifier;
3. **BoringSSL** for the handshake (TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305), independent of the limited TLS in `Security.framework` on 10.11;
4. **Signed updates** of security data (roots, CRLSet, CT log list, HSTS) verified by BoringSSL (`EVP_DigestVerify`), with atomic rollback.

> ⚠️ **Project status**: this repository contains the full application scaffolding, build and packaging scripts, Chromium integration patches, a **real and verified** security data bundle (Chrome Root Store + CT list), a signed update mechanism, GitHub Actions CI, and the **GitHub Pages** site. The `.pkg` binary must be compiled on a macOS host with a Chromium checkout and a `Developer ID Installer` certificate: Chromium source (~30 GB) and private signing keys are intentionally not versioned.

## Download

👉 **https://JumperGoroLee.github.io/MacNavigato/** (or the site configured in `site/config.js`)

The GitHub Pages site automatically fetches the latest `.pkg` from **GitHub Releases**, displays its SHA-256 checksum, runs a macOS compatibility check, and switches between **FR / EN / NL / عربي** (RTL).

To publish a release: `python scripts/make_release.py --pkg dist/MacNavigato-1.0.0.pkg --tag v1.0.0` then `gh release create ...` (or the `.github/workflows/build-release.yml` workflow).

## Quick start

```bash
# 1. Install Python dependencies for the security scripts
pip install -r requirements.txt

# 2. Regenerate / verify security data (Chrome Root Store + CT log list)
python scripts/update_security_data.py
python scripts/verify_security_data.py

# 3. Run the test suite
python -m unittest discover -s tests -v

# 4. On a macOS host with Xcode + depot_tools:
./scripts/bootstrap.sh
./scripts/build.sh
./scripts/package.sh --sign "Developer ID Installer: Your Name (TEAMID)"
./scripts/verify.sh
```

## Repository layout

| Directory | Purpose |
|---|---|
| `branding/` | MacNavigato identity: `config.gni`, `Info.plist`, entitlements, SVG icon + `.icns` generator, 4-language installer screens |
| `scripts/` | Bootstrap, GN/Ninja build, security data generation, signing, `.pkg` packaging, release |
| `patches/` | Chromium integration patches (macOS verifier, Chrome Root Store backport) |
| `src/updater/` | C++ reference implementation: anchor loading + BoringSSL signature verification |
| `data/security/` | **Real data**: `roots.pem`, `roots.json`, `ct_log_list.json`, signed `manifest.json` |
| `tests/` | Python unit tests + `badssl.com` validation matrix |
| `.github/workflows/` | Daily security CI, `.pkg` build/release, GitHub Pages deployment |
| `docs/` | 4-language technical docs (`docs/`, `docs/en/`, `docs/nl/`, `docs/ar/`): build, certificates, FAQ, roadmap, publishing |
| `site/` | FR / EN / NL / AR GitHub Pages site (home, download, compatibility, checksums) |

## Compatibility

| macOS version | Status | Notes |
|---|---|---|
| 10.11.6 El Capitan (15G22010) | ✅ Primary target | x86_64, tested in a dedicated VM |
| 10.10.5 Yosemite | ✅ Supported | `mac_deployment_target=10.10` |
| 10.9.5 Mavericks | ⚠️ Supported with options | Classic UI, GPU compositing disabled |
| 10.12 – 10.14 | ✅ Supported by the fork | Not a priority target |
| 10.15+ | ❌ Out of scope | Use official Chrome / Chromium |

## Known limitations (transparency)

- The JS/web engine remains tied to the legacy fork's Chromium branch: some very recent sites may require missing APIs.
- Widevine/DRM and WebAuthn/FIDO2 are partially limited on old OS versions (see the fork's documentation).
- Coverage of "future roots" depends on **regularly publishing signed updates**: without maintenance, any root store eventually becomes stale.
- Apple notarization is neither required nor applicable on 10.11.6; the `.pkg` is signed with `Developer ID Installer`.

## License

Own code: **BSD-3-Clause** (see `LICENSE`). Third-party components: Chromium (BSD), BoringSSL (ISC/OpenSSL), Chrome Root Store and Mozilla CA Bundle (MPL-2.0 / CC0 depending on source). See `docs/certificats.md` and `THIRD_PARTY_NOTICES.md`.

## Contributing

See `docs/build.md` for the build chain and `SECURITY.md` to report a vulnerability. Contributions to compatibility patches, 10.11.6 testing and security scripts are welcome.
