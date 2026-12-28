<html>
    <img class="logo" src="assets/icon.svg" alt="Icône MacNavigato">
    <h1>MacNavigato</h1>
    <p class="lead" data-i18n-html="hero_lead">A Chromium-based browser for Macs the system left behind: <strong>macOS 10.11.6 El Capitan and earlier</strong>, with genuinely up-to-date security certificates.</p>
    <div class="pill-row">
      <span class="pill gold" data-i18n="pill_primary">macOS 10.11.6 · 10.10 · 10.9</span>
      <span class="pill" data-i18n="pill_arch">x86_64</span>
      <span class="pill" data-i18n="pill_pkg">Signed .pkg installer</span>
      <span class="pill" data-i18n="pill_roots">Chrome Root Store</span>
      <span class="pill" data-i18n="pill_tls">TLS 1.3 / CT / CRLSet</span>
    </div>
    <div class="hero-actions">
      <a id="hero-download" class="btn btn-primary" href="https://github.com/JumperGoroLee/MacNavigato/releases" data-i18n="hero_download">View GitHub Releases</a>
      <a class="btn btn-secondary" href="download.html" data-i18n="hero_compat">Check compatibility</a>
    </div>
    <p id="release-note" class="release-note" data-i18n="release_loading">Unable to reach the GitHub API: check the Releases page directly.</p>
</html>
    

# MacNavigato

[🇫🇷 Français](README.md) · [🇬🇧 English](README.en.md) · [🇳🇱 Nederlands](README.nl.md) · [🇸🇦 العربية](README.ar.md)

> MacNavigato is a Chromium-based browser shipped as a signed .pkg for macOS 10.11.6 El Capitan and earlier.
> It bundles the Chrome Root Store and Certificate Transparency log list, verified and refreshed through signed updates, replacing the frozen system trust store while preserving user and enterprise Keychain certificates.

**Un navigateur basé sur Chromium, packagé en `.pkg`, conçu pour macOS 10.11.6 El Capitan et inférieurs (10.10 Yosemite, 10.9 Mavericks), avec un magasin de certificats de confiance mis à jour indépendamment du Keychain système figé.**

> ⚠️ **État du projet** : ce dépôt contient l'ensemble du code source applicatif, des scripts de build et d'empaquetage, des correctifs d'intégration Chromium, un jeu de données de sécurité **réel et vérifié** (Chrome Root Store + liste CT), un mécanisme de mise à jour signé, la CI GitHub Actions et le site **GitHub Pages**. Le binaire `.pkg` doit être compilé sur un hôte macOS disposant d'un checkout Chromium et d'un certificat `Developer ID Installer` : le code source de Chromium (~30 Go) et la signature privée ne sont volontairement pas versionnés.

---

## Pourquoi ce projet ?

Sur macOS 10.11.6, le magasin de racines du système est figé depuis 2015. Les racines récentes (**ISRG Root X1/X2** de Let's Encrypt, **Google Trust Services**, **Amazon Trust Services**, **Sectigo/UserTrust**, **DigiCert/GlobalSign** récents…) y sont absentes : Safari et les anciens Chrome échouent avec `NET::ERR_CERT_AUTHORITY_INVALID` sur une grande partie du web.

Chromium a officiellement abandonné 10.11/10.12 à partir de **M104**. MacNavigato repose donc sur :

1. Une **base Chromium legacy maintenue** (`blueboxd/chromium-legacy`, compatible 10.7 → 10.14) ;
2. Le **Chrome Root Store** et le **Chrome Certificate Verifier** (backportés depuis M108+) ou, en repli, l'injection d'ancres de confiance via `SecTrustSetAnchorCertificates` dans le vérificateur macOS ;
3. **BoringSSL** pour la poignée de main (TLS 1.2/1.3, X25519, AES-GCM, ChaCha20-Poly1305), indépendamment du TLS limité de `Security.framework` sur 10.11 ;
4. Une **mise à jour signée** des données de sécurité (racines, CRLSet, liste CT, HSTS) vérifiée par BoringSSL (`EVP_DigestVerify`), avec rollback atomique.

## Téléchargement

👉 **https://JumperGoroLee.github.io/MacNavigato/** (ou le site configuré dans `site/config.js`)

Le site GitHub Pages récupère automatiquement le dernier `.pkg` depuis **GitHub Releases**, affiche sa somme SHA-256 et propose un test de compatibilité avec votre version de macOS (FR / EN / NL / عربي).

Pour publier une release : `python scripts/make_release.py --pkg dist/MacNavigato-1.0.0.pkg --tag v1.0.0` puis `gh release create ...` (ou le workflow `.github/workflows/build-release.yml`).

## Démarrage rapide

```bash
# 1. Installer les dépendances Python des scripts de sécurité
pip install -r requirements.txt

# 2. Régénérer / vérifier les données de sécurité (Chrome Root Store + liste CT)
python scripts/update_security_data.py
python scripts/verify_security_data.py

# 3. Lancer les tests
python -m unittest discover -s tests -v

# 4. Sur un hôte macOS avec Xcode + depot_tools :
./scripts/bootstrap.sh
./scripts/build.sh
./scripts/package.sh --sign "Developer ID Installer: Votre Nom (TEAMID)"
./scripts/verify.sh
```

## Arborescence

| Dossier | Rôle |
|---|---|
| `branding/` | Identité MacNavigato : `config.gni`, `Info.plist`, entitlements, icône SVG + générateur `.icns`, écrans d'installation en 4 langues |
| `scripts/` | Bootstrap, build GN/Ninja, génération des données de sécurité, signature, packaging `.pkg`, release |
| `patches/` | Correctifs d'intégration Chromium (vérificateur macOS, backport Chrome Root Store) |
| `src/updater/` | Implémentation de référence C++ : chargement des ancres + vérification de signature BoringSSL |
| `data/security/` | **Données réelles** : `roots.pem`, `roots.json`, `ct_log_list.json`, `manifest.json` signé |
| `tests/` | Tests unitaires Python + matrice de validation `badssl.com` |
| `.github/workflows/` | CI sécurité (quotidienne), build/release `.pkg`, déploiement GitHub Pages |
| `docs/` | Documentation technique en 4 langues (`docs/`, `docs/en/`, `docs/nl/`, `docs/ar/`) : build, certificats, FAQ, feuille de route, publication |
| `site/` | Site statique GitHub Pages FR / EN / NL / AR (accueil, téléchargement, compatibilité, checksums) |

## Compatibilité

| Version macOS | Statut | Notes |
|---|---|---|
| 10.11.6 El Capitan (15G22010) | ✅ Cible principale | x86_64, testée en VM dédiée |
| 10.10.5 Yosemite | ✅ Supportée | `mac_deployment_target=10.10` |
| 10.9.5 Mavericks | ⚠️ Supportée avec options | UI classique, GPU compositing désactivé |
| 10.12 – 10.14 | ✅ Supportée par le fork | Non ciblée prioritairement |
| 10.15+ | ❌ Hors périmètre | Utiliser Chrome / Chromium officiel |

## Limites connues (transparence)

- Le moteur JS/web reste lié à la branche Chromium du fork legacy : certains sites très récents peuvent demander des API absentes.
- Widevine/DRM et WebAuthn/FIDO2 sont partiellement limités sur les OS anciens (cf. documentation du fork).
- La couverture des « futures racines » repose sur la **publication régulière de mises à jour signées** : sans maintenance, tout magasin de racines finit par périmer.
- Aucune notarisation Apple n'est exigée ni applicable sur 10.11.6 ; le `.pkg` est signé `Developer ID Installer`.

## Licence

Code propre : **BSD-3-Clause** (voir `LICENSE`). Composants tiers : Chromium (BSD), BoringSSL (ISC/ OpenSSL), Chrome Root Store et Mozilla CA Bundle (MPL-2.0 / CC0 selon la source). Voir `docs/certificats.md` et `THIRD_PARTY_NOTICES.md`.

## Contribuer

Voir `docs/build.md` pour la chaîne de build et `SECURITY.md` pour signaler une faille. Les contributions sur les patches de compatibilité, les tests 10.11.6 et les scripts de sécurité sont bienvenues.
