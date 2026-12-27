# Mentions de licences tierces — MacNavigato

MacNavigato redistribute ou dérive de composants soumis à leurs propres licences :

| Composant | Origine | Licence |
|---|---|---|
| Chromium | https://chromium.googlesource.com/chromium/src | BSD-3-Clause et licences des sous-projets (`LICENSE`, `LICENSE.chromium_os`) |
| BoringSSL | https://github.com/google/boringssl | ISC / OpenSSL-style |
| Chrome Root Store (`root_store.certs`, `root_store.textproto`) | https://chromium.googlesource.com/chromium/src/+/main/net/data/ssl/chrome_root_store/ | Données publiées par Google, soumises aux conditions du dépôt Chromium (BSD-3-Clause) |
| Mozilla CA Bundle (`cacert.pem`, source de repli) | https://curl.se/docs/caextract.html | MPL-2.0 (certificats individuels : domaine public / licences propres aux CAs) |
| Liste des journaux Certificate Transparency | https://www.gstatic.com/ct/log_list/v3/log_list.json | Données publiques Google |

Les fichiers `data/security/*` sont **générés automatiquement** par
`scripts/update_security_data.py` à partir des sources ci-dessus ; ne pas les
modifier à la main.
