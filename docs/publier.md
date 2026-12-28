# Publier MacNavigato sur GitHub + activer GitHub Pages

[🇫🇷 Français](publier.md) · [🇬🇧 English](en/publish.md) · [🇳🇱 Nederlands](nl/publiceren.md) · [🇸🇦 العربية](ar/publish.md)

## 1. Créer le dépôt et pousser ce projet

Depuis `C:\Users\lazar\MacNavigato` (ou là où vous avez cloné le dépôt) :

```bash
git init
git add .
git commit -m "MacNavigato 0.1.0 : socle, données de sécurité, CI et site Pages"
git branch -M main
```

Créez le dépôt vide **public** `MacNavigato` sur https://github.com/new
(ou avec GitHub CLI : `gh repo create MacNavigato --public --source=. --remote=origin`).

Puis :

```bash
git remote add origin git@github.com:<VOTRE_PSEUDO>/MacNavigato.git
git push -u origin main
```

> Si la clé SSH n'est pas encore associée à votre compte GitHub :
> `cat ~/.ssh/id_ed25519.pub` → GitHub → Settings → SSH and GPG keys → New SSH key.

## 2. Adapter le site à votre pseudo

Éditer `site/config.js` :

```js
window.MACNAVIGATO_CONFIG = {
  owner: "<VOTRE_PSEUDO>",
  repo: "MacNavigato",
  ...
};
```

Puis `git add site/config.js && git commit -m "Config site" && git push`.

## 3. Activer GitHub Pages

1. GitHub → dépôt **MacNavigato** → **Settings** → **Pages**.
2. **Build and deployment** → **Source : GitHub Actions**.
3. Le workflow `.github/workflows/pages.yml` se déclenche automatiquement à chaque push sur `main`.
4. URL finale : **https://JumperGoroLee.github.io/MacNavigato/**.
5. (Optionnel) Settings → **General** → **Features** → cocher « Projects » pour pouvoir
   ajouter le lien du site/la carte du dépôt dans vos GitHub Projects.

## 4. Configurer les secrets de signature (avant la première release)

```bash
# Générer la clé HORS du dépôt, par exemple dans %USERPROFILE%\macnavigato-keys\
python scripts/sign_update.py --generate-dev-key C:\chemin\hors-depot\update_signing_key.pem \
    --header src/updater/signing_public_key.h
```

⚠️ La commande `--generate-dev-key` sert au développement ; pour la production, générer
une vraie clé unique avec `python -c "from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey; ..."`
ou `openssl genpkey -algorithm ed25519 -out update_signing_key.pem`, puis exporter la publique
vers `src/updater/signing_public_key.h` via `--export-public-key`.

GitHub → Settings → **Secrets and variables → Actions → New repository secret** :

| Secret | Valeur |
|---|---|
| `MACNAVIGATO_UPDATE_SIGNING_KEY` | Chemin ou contenu PEM de la clé privée Ed25519 (le workflow l'écrit dans un fichier temporaire) |
| `MACNAVIGATO_APP_P12` / `MACNAVIGATO_APP_P12_PASSWORD` | Certificat `Developer ID Application` (base64 du `.p12`) + mot de passe |
| `MACNAVIGATO_INSTALLER_P12` / `MACNAVIGATO_INSTALLER_P12_PASSWORD` | Certificat `Developer ID Installer` (base64 du `.p12`) + mot de passe |

## 5. Runner macOS legacy pour la release

Les GitHub-hosted runners n'ont plus de Xcode compatible 10.11. Utiliser un
**self-hosted runner** sur macOS 11 + Xcode 12.4 avec `depot_tools` installé :
Settings → **Actions** → **Runners** → **New self-hosted runner** → étiquettes
`self-hosted`, `macOS`, `legacy`.

Le workflow `build-release.yml` cible `runs-on: [self-hosted, macOS, legacy]`.

## 6. Publier une release téléchargeable

Une fois le `.pkg` produit et signé :

```bash
gh release create v0.2.0 \
  dist/MacNavigato-0.2.0.pkg \
  dist/MacNavigato-0.2.0.pkg.sha256 \
  dist/release-manifest.json \
  --title "MacNavigato 0.2.0" \
  --notes "Première build pour macOS 10.11.6 — Chrome Root Store v46"
```

Le site GitHub Pages récupère automatiquement le `.pkg` le plus récent via
`https://api.github.com/repos/<owner>/MacNavigato/releases/latest`, affiche sa
taille, sa somme SHA-256 et la révision du magasin de racines.
