# Backport du Chrome Certificate Verifier + Chrome Root Store (M108+)

Cette approche remplace complètement la dépendance au magasin figé de macOS 10.11
en réutilisant le vérificateur multiplateforme de Chromium.

## Pourquoi

Chromium a activé le **Chrome Root Store** et le **Chrome Certificate Verifier** sur macOS
progressivement en **M105 → M108**. Le code existe donc dans les branches modernes et
fonctionne sur un `mac_deployment_target=10.11` dès lors que les appels API macOS
sont gardés sous `#if BUILDFLAG(MAC_OS_10_11_COMPAT)` ou repliés vers les équivalents 10.11.

## Étapes

1. **Identifier les fichiers à backporter** depuis une branche M108–M115 :
   - `net/cert/cert_verifier.cc` / `cert_verifier_mac.cc`
   - `net/cert/chrome_root_store/` (`root_store.data`, `cert_verifier`)
   - `net/data/ssl/chrome_root_store/` (`root_store.certs`, `root_store.textproto`,
     `signer_keys.pem`, `signer_set.textproto`)
   - `components/certificate_transparency/` (liste des journaux CT)
   - `components/component_updater/crl_set_component_installer.cc`
   - `net/http/transport_security_state_static.json` (HSTS preload)
2. **Remplacer la source des ancres** : `net/data/ssl/chrome_root_store/root_store.certs`
   est régénéré par `scripts/update_security_data.py` (version 46 actuellement, 95 racines),
   et les empreintes SHA-256 sont croisées avec `root_store.textproto`.
3. **Conserver le Keychain utilisateur** : le vérificateur Chrome sur macOS lit
   `SecTrustSettingsCopyTrustSettings` / les keychains Default et System pour les
   ajouts locaux (documentation officielle : `net/data/ssl/chrome_root_store/faq.md`).
   Sur 10.11, utiliser `SecTrustSettingsCopyCertificates(kSecTrustSettingsDomainUser)`
   et `kSecTrustSettingsDomainAdmin` (disponibles sur 10.11) pour ne pas casser mTLS/MITM.
4. **Désactiver le chemin système** dans la configuration GN :
   ```gn
   use_chrome_root_store = true
   chrome_root_store_verifier_enabled = true
   ```
5. **Mettre à jour les données via component updater** : la mise à jour du Chrome Root
   Store et de la CRLSet arrive sous forme de composants signés par les clés de Chromium
   (`signer_keys.pem`) ; conserver ce mécanisme ou le remplacer par le paquet signé
   Ed25519 de MacNavigato (`scripts/make_release.py --update-payload`).
6. **Tests** : `net_unittests --gtest_filter='*CertVerifier*:*ChromeRootStore*:*CT*'`
   + matrice `tests/badssl_matrix.json` sur VM 10.11.6.

## Avantages / inconvénients

| | Backport Chrome Verifier | Injection `SecTrustSetAnchorCertificates` |
|---|---|---|
| Indépendance du système | Maximale | Bonne (ancres combinées) |
| Quantité de code | Importante (~15–20 fichiers + tests) | Faible (~150 lignes) |
| Risque de conflit au rebase | Moyen | Faible |
| Recommandation | Cible à terme | ✅ Point de départ rapide |
