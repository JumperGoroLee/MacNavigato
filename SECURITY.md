# Politique de sécurité — MacNavigato

## Signaler une vulnérabilité

Ne pas ouvrir d'issue publique pour une faille de sécurité. Utiliser les
**GitHub Security Advisories** (« Report a vulnerability ») du dépôt, ou
contacter le mainteneur via `security@` / message privé GitHub.

Merci d'inclure : version de MacNavigato, version macOS, révision du magasin
de racines (`data/security/manifest.json`), URL de reproduction et journal
`chrome://net-internals/#events`.

## Modèle de menace

- **Racines de confiance** : le bundle embarqué (`roots.pem`) et ses mises à
  jour signées constituent la source de vérité. Le Keychain système de 10.11
  n'est pas utilisé comme ancre par défaut ; seules les racines ajoutées
  explicitement par l'utilisateur/entreprise sont conservées en complément.
- **Signature des mises à jour de données** : clé Ed25519 privée détenue par
  le mainteneur (GitHub Secret `MACNAVIGATO_UPDATE_SIGNING_KEY`), clé publique
  intégrée au binaire (`src/updater/signing_public_key.h`). Vérification avec
  BoringSSL `EVP_DigestVerify`, écriture atomique + rollback.
- **Révocation** : CRLSet, OCSP stapling, Certificate Transparency (SCT) et
  HSTS preload sont rafraîchis à chaque build.
- **TLS** : BoringSSL uniquement ; TLS 1.0/1.1, SSLv3, RC4, 3DES et SHA-1
  désactivés.

## Bonnes pratiques de release

1. `python scripts/update_security_data.py` puis `python scripts/verify_security_data.py`
2. `python scripts/sign_update.py` (utilise le secret CI, jamais une clé_commitée)
3. `./scripts/build.sh && ./scripts/package.sh && ./scripts/verify.sh`
4. Publicer `.pkg`, `.pkg.sha256` et `release-manifest.json` sur GitHub Releases
5. Vérifier `pkgutil --check-signature` avant publication
