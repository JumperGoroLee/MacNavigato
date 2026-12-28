# Certificaten- en TLS-beveiligingsarchitectuur — MacNavigato

[🇫🇷 Français](../certificats.md) · [🇬🇧 English](../en/certificates.md) · [🇳🇱 Nederlands](certificaten.md) · [🇸🇦 العربية](../ar/certificates.md)

## Het probleem op macOS 10.11.6

De rootopslag van El Capitan is sinds 2015 bevroren (laatste grote update vóór het einde van de ondersteuning). Later aangemaakte roots ontbreken:

- **ISRG Root X1 / X2** (Let's Encrypt) — cross-ondertekening door DST Root CA X3 verlopen;
- **Google Trust Services**, **Amazon Trust Services**, recente **Sectigo/UserTrust**, **DigiCert Global Root G2/G3**, **GlobalSign R3/R6**…

Gevolg: `NET::ERR_CERT_AUTHORITY_INVALID` op een groot deel van het web, zelfs met een actuele browser. Bovendien stopt `Security.framework` op 10.11 bij **TLS 1.2**.

## De oplossing van MacNavigato

```
┌─────────────────────────────────────────────────────────────────┐
│ Dagelijkse CI                                                   │
│  Chrome Root Store (root_store.certs + textproto + md)           │
│  + CT v3-logboeklijst (+ optioneel HSTS, CRLSet via updater)    │
│        │  kruiscontrole van SHA-256-vingerafdrukken              │
│        ▼                                                        │
│  data/security/{roots.pem,roots.json,ct_log_list.json,          │
│                 manifest.json}                                  │
│        │  Ed25519-handtekening (GitHub-secret, sleutel buiten repo)│
│        ▼                                                        │
│  Ondertekend .pkg + release-manifest.json + update-payload.bin   │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS (BoringSSL, actuele opslag)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ Runtime macOS 10.11.6                                           │
│  VerifyEd25519Signature (BoringSSL EVP_DigestVerify)             │
│  → SHA-256(roots.pem) == manifest.files["roots.pem"].sha256      │
│  → RootStoreLoader::Reload() atomisch + rollback                 │
│  → SecTrustSetAnchorCertificates(..., false)                     │
│      = meegeleverde roots + Sleutelhanger gebruiker / bedrijf    │
│  → BoringSSL: TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305   │
│  → CertVerifier: CRLSet, OCSP stapling, CT (SCT), HSTS,          │
│    weigert SHA-1 / RC4 / 3DES / RSA < 2048 bits                  │
└─────────────────────────────────────────────────────────────────┘
```

## Waarom `SecTrustSetAnchorCertificatesOnly(trust, false)`?

Met `true` worden alleen de meegeleverde roots geaccepteerd en zouden bedrijfscertificaten (MITM-proxy) of mTLS-clientcertificaten in de Sleutelhanger breken. Met `false` **vullen** de meegeleverde roots de Sleutelhanger aan zonder expliciete gebruikerskeuzes te overschrijven.

## Twee implementaties van de verifieerder (zie `patches/`)

1. **Overzetten van Chrome Certificate Verifier + Chrome Root Store (M108+)** : doelarchitectuur, onafhankelijk van de systeem-Sleutelhanger voor publieke roots.
2. **Rootinjectie in `ssl_platform_verifier_mac.cc`** : lichte patch, aanbevolen startpunt (~150 regels), compatibel met `SecTrustEvaluate` op 10.11.

## Belangrijk: «alle toekomstige certificaten»

Geen enkele statische opslag kan toekomstige roots voor altijd dekken (het CA/B Forum voegt en verwijdert CA's). Echte dekking berust op:

- **dagelijkse CI** (`security-data.yml`) die de gegevens opnieuw genereert en verifieert;
- de **ondertekende update in de browser** (`src/updater/`);
- **regelmatige publicatie van releases** door de beheerder.

## Handmatig verifiëren

```bash
python3 scripts/verify_security_data.py --data-dir data/security
python3 scripts/verify_security_data.py --data-dir /kopie/ondertekend \
    --public-key tests/fixtures/dev_signing_key.pub --require-signature
python3 -m unittest discover -s tests -v
```

`tests/badssl_matrix.json` bevat 10 positieve en 8 negatieve TLS-gevallen om op een 10.11.6-VM te valideren.
