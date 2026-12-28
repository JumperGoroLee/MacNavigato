# Architecture des certificats et de la sécurité TLS

[🇫🇷 Français](certificats.md) · [🇬🇧 English](en/certificates.md) · [🇳🇱 Nederlands](nl/certificaten.md) · [🇸🇦 العربية](ar/certificates.md)

## Le problème sur macOS 10.11.6

Le magasin de racines d'El Capitan est figé depuis 2015 (dernière mise à jour majeure
avant l'arrêt du support). Les racines créées ensuite sont absentes :

- **ISRG Root X1 / X2** (Let's Encrypt) — cross-signation DST Root CA X3 expirée ;
- **Google Trust Services**, **Amazon Trust Services**, **Sectigo/UserTrust** récents,
  **DigiCert Global Root G2/G3**, **GlobalSign R3/R6**…

Résultat : `NET::ERR_CERT_AUTHORITY_INVALID` sur une grande partie du web, même avec
un navigateur à jour. De plus, `Security.framework` sur 10.11 s'arrête à **TLS 1.2**.

## La solution MacNavigato

```
┌─────────────────────────────────────────────────────────────────┐
│ CI quotidienne                                                  │
│  Chrome Root Store (root_store.certs + textproto + md)           │
│  + liste CT v3 (+ HSTS preload, CRLSet via component updater)    │
│        │  vérification croisée des empreintes SHA-256            │
│        ▼                                                        │
│  data/security/{roots.pem,roots.json,ct_log_list.json,          │
│                 manifest.json}                                  │
│        │  signature Ed25519 (secret GitHub, clé privée hors dépôt)│
│        ▼                                                        │
│  .pkg signé + release-manifest.json + update-payload.bin         │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS (BoringSSL, magasin courant)
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│ Runtime macOS 10.11.6                                           │
│  VerifyEd25519Signature (BoringSSL EVP_DigestVerify)             │
│  → SHA-256(roots.pem) == manifest.files["roots.pem"].sha256      │
│  → RootStoreLoader::Reload() atomique + rollback                 │
│  → SecTrustSetAnchorCertificates(..., false)                     │
│      = racines embarquées + Keychain utilisateur/entreprise      │
│  → BoringSSL : TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305   │
│  → CertVerifier : CRLSet, OCSP stapling, CT (SCT), HSTS,         │
│    refus SHA-1 / RC4 / 3DES / RSA < 2048 bits                    │
└─────────────────────────────────────────────────────────────────┘
```

## Pourquoi `SecTrustSetAnchorCertificatesOnly(trust, false)` ?

Avec `true`, seules les racines embarquées seraient acceptées et les certificats
d'entreprise (proxy MITM) ou clients mTLS ajoutés dans le Trousseau d'accès cesseraient
de fonctionner. Avec `false`, les ancres embarquées **complètent** le Keychain sans
remplacer les choix explicites de l'utilisateur.

## Deux implémentations du vérificateur (voir `patches/`)

1. **Backport du Chrome Certificate Verifier + Chrome Root Store (M108+)** : approche
   cible, indépendante du Keychain système pour les racines publiques.
2. **Injection d'ancres dans `ssl_platform_verifier_mac.cc`** : patch léger, point de
   départ recommandé (~150 lignes), compatible `SecTrustEvaluate` sur 10.11.

## Point important : « toutes les nouvelles certificats »

Aucun magasin statique ne peut couvrir éternellement les futures racines (le CA/B Forum
ajoute et retire des CAs). La garantie réelle repose sur :

- la **CI quotidienne** (`security-data.yml`) qui régénère et vérifie les données ;
- la **mise à jour signée** dans le navigateur (`src/updater/`) ;
- la **publication régulière** de releases par le mainteneur.

## Vérification manuelle

```bash
python3 scripts/verify_security_data.py --data-dir data/security
python3 scripts/verify_security_data.py --data-dir /copie/signee \
    --public-key tests/fixtures/dev_signing_key.pub --require-signature
python3 -m unittest discover -s tests -v
```

La matrice `tests/badssl_matrix.json` liste les 10 cas positifs et 8 cas négatifs
à valider sur une VM 10.11.6.
