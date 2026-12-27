# Composant de mise à jour signée — MacNavigato

Ce code C++ est l'implémentation de référence à intégrer dans le checkout Chromium.

## Flux de vérification

1. `scripts/update_security_data.py` télécharge le **Chrome Root Store** et la **liste CT**,
   vérifie les empreintes déclarées dans `root_store.textproto` et écrit `roots.pem`,
   `roots.json`, `ct_log_list.json` et `manifest.json`.
2. En CI, `scripts/sign_update.py` signe `SHA-256(canonical_payload(manifest.json))`
   avec une clé **Ed25519** privée (secret GitHub, jamais versionnée).
3. Au lancement et à chaque mise à jour, `RootStoreLoader::Reload()` :
   - vérifie la signature avec la clé publique compilée (`signing_public_key.h`) via
     **BoringSSL `EVP_DigestVerify`** ;
   - vérifie l'empreinte SHA-256 de `roots.pem` contre le manifeste ;
   - convertit les PEM en `SecCertificateRef` et remplace les ancres **atomiquement** ;
   - en cas d'échec, conserve le magasin précédent (**rollback**).
4. `patches/chromium-mac-root-store.patch` injecte ces ancres avant `SecTrustEvaluate`
   avec `SecTrustSetAnchorCertificatesOnly(trust, false)` (Keychain conservé).

## Clé publique

`signing_public_key.h` contient actuellement une **clé de développement** générée par :

```bash
python scripts/sign_update.py --generate-dev-key tests/fixtures/dev_signing_key.pem \
    --header src/updater/signing_public_key.h
```

⚠️ **En production**, régénérer la clé hors du dépôt, stocker la privée dans le secret
GitHub `MACNAVIGATO_UPDATE_SIGNING_KEY` et exporter la publique :

```bash
python scripts/sign_update.py --export-public-key /chemin/update_signing_key.pub \
    --header src/updater/signing_public_key.h
```

## Note d'intégration

Le manifeste généré contient `canonical_payload_sha256` : le digest SHA-256 de sa
représentation canonique (Python `sort_keys=True`, `separators=(',', ':')`). Le C++
vérifie directement ce digest avec `VerifyEd25519Signature`, ce qui évite toute
divergence de sérialisation JSON entre Python et C++. Le fichier `roots.pem` est
ensuite contrôlé avec `crypto::SHA256HashString` contre `files["roots.pem"]["sha256"]`
avant toute injection dans `SecTrust`.
