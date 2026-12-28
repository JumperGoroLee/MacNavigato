# FAQ — MacNavigato

[🇫🇷 Français](../faq.md) · [🇬🇧 English](../en/faq.md) · [🇳🇱 Nederlands](../nl/faq.md) · [🇸🇦 العربية](../ar/faq.md)

### Does MacNavigato replace Safari?
No. It fixes TLS validation for *its own* connections. Safari keeps using 10.11.6's frozen system Keychain. To fix Safari too, the optional `sudo ./scripts/install_roots_10_11.sh` installs recent roots into the system Keychain (with backup and `--uninstall` to revert).

### Why a `.pkg` instead of a plain `.app` archive?
The `.pkg` checks the macOS version before installing, places the app in `/Applications`, runs `preinstall`/`postinstall` scripts and can be signed `Developer ID Installer` — essential for clean distribution on 10.11.6.

### Does it work on macOS 10.9 / 10.10?
Yes, via `./scripts/build.sh --target=10.9` or `--target=10.10`, with some legacy UI and GPU limitations inherited from the Chromium fork. The primary tested target remains **10.11.6 (15G22010)**.

### What about macOS 10.15+?
The `.pkg` intentionally blocks installation above 10.14 (`distribution.xml`). On those systems, official Chrome/Chromium is preferable.

### Why not use the latest Chromium directly?
Chromium removed 10.11/10.12 support in **M104**. The `blueboxd/chromium-legacy` fork maintains compatibility patches for 10.7–10.14; we build on it instead of attempting an unmaintainable manual backport.

### Is the `.pkg` notarized by Apple?
No: notarization is not required nor applicable on 10.11.6. The package is signed with a `Developer ID Installer` certificate and verifiable via `pkgutil --check-signature`.

### What happens if a root update is corrupted?
The Ed25519 signature and SHA-256 fingerprint of `roots.pem` are verified before loading. On failure, the previous store stays active (**atomic rollback**).

### Will my enterprise / MITM proxy certificates break?
No: `SecTrustSetAnchorCertificatesOnly(trust, false)` keeps roots added to Keychain, and client mTLS certificates remain usable.

### Where do I download the latest version?
On the project's GitHub Pages site (link in `site/config.js`), which queries GitHub Releases and displays the `.pkg` SHA-256 checksum.

### Can I build from Windows or Linux?
Not for the `.pkg` (Apple tools required), but yes for the Python security-data scripts, tests and the GitHub Pages site — as this repository demonstrates.
