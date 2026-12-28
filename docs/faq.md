# FAQ — MacNavigato

[🇫🇷 Français](faq.md) · [🇬🇧 English](en/faq.md) · [🇳🇱 Nederlands](nl/faq.md) · [🇸🇦 العربية](ar/faq.md)

### MacNavigato remplace-t-il Safari ?
Non. Il corrige la validation TLS pour *ses propres* connexions. Safari continue
d'utiliser le Keychain système figé de 10.11.6. Pour corriger aussi Safari, le script
optionnel `sudo ./scripts/install_roots_10_11.sh` installe les racines récentes dans le
Keychain système (sauvegarde + `--uninstall` pour revenir en arrière).

### Pourquoi un `.pkg` et pas une simple archive `.app` ?
Le `.pkg` vérifie la version macOS avant installation, place l'application dans
`/Applications`, exécute les scripts `preinstall`/`postinstall` et peut être signé
`Developer ID Installer` — indispensable pour une distribution propre sur 10.11.6.

### Est-ce que ça fonctionne sur macOS 10.9 / 10.10 ?
Oui, via `./scripts/build.sh --target=10.9` ou `--target=10.10`, avec certaines
limitations d'UI et de GPU héritées du fork Chromium legacy. La cible principale
testée reste **10.11.6 (15G22010)**.

### Et sur macOS 10.15+ ?
Le `.pkg` bloque volontairement l'installation au-delà de 10.14 (`distribution.xml`).
Sur ces systèmes, le Chrome/Chromium officiel est préférable.

### Pourquoi ne pas utiliser directement le dernier Chromium ?
Chromium a retiré le support de 10.11/10.12 en **M104**. Le fork
`blueboxd/chromium-legacy` maintient les patches de compatibilité pour 10.7–10.14 ;
nous nous appuyons dessus plutôt que de tenter un backport manuel non tenable.

### Le `.pkg` est-il notarisé par Apple ?
Non : la notarisation n'est pas exigée ni applicable sur 10.11.6. Le paquet est signé
avec un certificat `Developer ID Installer` et vérifiable par `pkgutil --check-signature`.

### Que se passe-t-il si une mise à jour de racines est corrompue ?
La signature Ed25519 et l'empreinte SHA-256 de `roots.pem` sont vérifiées avant tout
chargement. En cas d'échec, le magasin précédent reste actif (**rollback atomique**).

### Les certificats de mon entreprise / mon proxy MITM vont-ils casser ?
Non : `SecTrustSetAnchorCertificatesOnly(trust, false)` conserve les racines ajoutées
dans le Trousseau d'accès, et les certificats clients mTLS restent utilisables.

### Où télécharger la dernière version ?
Sur le site GitHub Pages du projet (lien dans `site/config.js`), qui interroge
l'API GitHub Releases et affiche la somme SHA-256 du `.pkg`.

### Puis-je compiler depuis Windows ou Linux ?
Non pour le `.pkg` (outils Apple requis), mais oui pour les scripts Python de données
de sécurité, les tests et le site GitHub Pages — comme ce dépôt le démontre.
