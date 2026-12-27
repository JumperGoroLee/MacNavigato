# Patches Chromium — MacNavigato

Ces fichiers documentent et fournissent les points d'intégration dans le checkout
Chromium legacy (`blueboxd/chromium-legacy`, branche `master.lion` ou branche stable).

> **Important** : les numéros de lignes varient selon la branche Chromium. Le patch
> `.patch` est un **patch de référence** : `scripts/bootstrap.sh` tente `git apply --3way`
> et avertit en cas de conflit. Vérifier toujours le résultat avec `git diff` avant compilation.

## Stratégie recommandée (par ordre de préférence)

1. **Backport du Chrome Certificate Verifier + Chrome Root Store (M108+)** — voir
   `chrome_root_store_backport.md`. C'est l'approche la plus propre : le vérificateur
   natif de Chromium, déjà utilisé sur Linux/ChromeOS, remplace `SecTrustEvaluate`
   pour les racines publiques tout en lisant les ajouts du Keychain macOS.
2. **Injection d'ancres dans le vérificateur macOS (repli, plus petit)** — voir
   `chromium-mac-root-store.patch`. Charge `roots.pem` embarqué et l'injecte via
   `SecTrustSetAnchorCertificates` + `SecTrustSetAnchorCertificatesOnly(false)`,
   ce qui conserve les racines utilisateur/entreprise.

Dans les deux cas, la pile TLS reste **BoringSSL** (`net/socket/ssl_client_socket_impl.cc`) :
`Security.framework` sur 10.11 ne fournit pas TLS 1.3.

## Données de sécurité à rafraîchir ensemble

| Donnée | Fichier dans le checkout | Source |
|---|---|---|
| Racines | `chrome/app/macnavigato_security/roots.pem` | `scripts/update_security_data.py` (Chrome Root Store v46+) |
| CRLSet | Component updater (`components/component_updater/crl_set_component_installer.cc`) | Infrastructure Chromium |
| Liste CT | `chrome/app/macnavigato_security/ct_log_list.json` | `gstatic.com/ct/log_list/v3/log_list.json` |
| HSTS preload | `net/http/transport_security_state_static.json` | Chromium `main` |
