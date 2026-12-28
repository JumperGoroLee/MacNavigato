# Certificate & TLS security architecture — MacNavigato

[🇫🇷 Français](../certificats.md) · [🇬🇧 English](../en/certificates.md) · [🇳🇱 Nederlands](../nl/certificaten.md) · [🇸🇦 العربية](../ar/certificates.md)

## The problem on macOS 10.11.6

El Capitan's root store has been frozen since 2015 (last major update before support ended). Roots created later are missing:

- **ISRG Root X1 / X2** (Let's Encrypt) — cross-signing by DST Root CA X3 expired;
- **Google Trust Services**, **Amazon Trust Services**, recent **Sectigo/UserTrust**, **DigiCert Global Root G2/G3**, **GlobalSign R3/R6**…

Result: `NET::ERR_CERT_AUTHORITY_INVALID` on a large part of the web, even with an up-to-date browser. In addition, `Security.framework` on 10.11 stops at **TLS 1.2**.

## The MacNavigato solution

```
┌─────────────────────────────────────────────────────────────────┐
│ Daily CI                                                        │
│  Chrome Root Store (root_store.certs + textproto + md)           │
│  + CT v3 log list (+ optional HSTS preload, CRLSet via updater)  │
│        │  SHA-256 fingerprint cross-check                        │
│        ▼                                                        │
│  data/security/{roots.pem,roots.json,ct_log_list.json,          │
│                 manifest.json}                                  │
│        │  Ed25519 signature (GitHub secret, private key off-repo)│
│        ▼                                                        │
│  Signed .pkg + release-manifest.json + update-payload.bin        │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS (BoringSSL, current store)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ Runtime macOS 10.11.6                                           │
│  VerifyEd25519Signature (BoringSSL EVP_DigestVerify)             │
│  → SHA-256(roots.pem) == manifest.files["roots.pem"].sha256      │
│  → RootStoreLoader::Reload() atomic + rollback                   │
│  → SecTrustSetAnchorCertificates(..., false)                     │
│      = embedded roots + user/enterprise Keychain                 │
│  → BoringSSL: TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305    │
│  → CertVerifier: CRLSet, OCSP stapling, CT (SCT), HSTS,          │
│    rejects SHA-1 / RC4 / 3DES / RSA < 2048 bits                  │
└─────────────────────────────────────────────────────────────────┘
```

## Why `SecTrustSetAnchorCertificatesOnly(trust, false)`?

With `true`, only embedded roots would be accepted and enterprise (MITM proxy) or client mTLS certificates added to Keychain would stop working. With `false`, embedded anchors **complement** the Keychain without overriding explicit user choices.

## Two verifier implementations (see `patches/`)

1. **Backport of Chrome Certificate Verifier + Chrome Root Store (M108+)** : target approach, independent of the system Keychain for public roots.
2. **Anchor injection in `ssl_platform_verifier_mac.cc`** : lightweight patch, recommended starting point (~150 lines), compatible with `SecTrustEvaluate` on 10.11.

## Important: "all future certificates"

No static store can cover future roots forever (the CA/B Forum adds and removes CAs). Real coverage relies on:

- **daily CI** (`security-data.yml`) that regenerates and verifies the data;
- the **signed in-browser update** (`src/updater/`);
- **regular release publication** by the maintainer.

## Manual verification

```bash
python3 scripts/verify_security_data.py --data-dir data/security
python3 scripts/verify_security_data.py --data-dir /signed/copy \
    --public-key tests/fixtures/dev_signing_key.pub --require-signature
python3 -m unittest discover -s tests -v
```

`tests/badssl_matrix.json` lists 10 positive and 8 negative TLS cases to validate on a 10.11.6 VM.
