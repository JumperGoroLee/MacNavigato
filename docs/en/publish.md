# Publish MacNavigato on GitHub + enable GitHub Pages

[🇫🇷 Français](../publier.md) · [🇬🇧 English](../en/publish.md) · [🇳🇱 Nederlands](../nl/publiceren.md) · [🇸🇦 العربية](../ar/publish.md)

## 1. Create the repository and push this project

From `C:\Users\lazar\MacNavigato` (or your clone):

```bash
git init
git add .
git commit -m "MacNavigato 0.1.0: foundation, signed root store, CI and GitHub Pages"
git branch -M main
```

Create the empty **public** `MacNavigato` repository at https://github.com/new
(or with GitHub CLI: `gh repo create MacNavigato --public --source=. --remote=origin`).

Then:

```bash
git remote add origin git@github.com:<YOUR_USERNAME>/MacNavigato.git
git push -u origin main
```

> If your SSH key is not yet linked to your GitHub account:
> `cat ~/.ssh/id_ed25519.pub` → GitHub → Settings → SSH and GPG keys → New SSH key.

## 2. Adapt the site to your username

Edit `site/config.js`:

```js
window.MACNAVIGATO_CONFIG = {
  owner: "<YOUR_USERNAME>",
  repo: "MacNavigato",
  ...
};
```

Then `git add site/config.js && git commit -m "Config site" && git push`.

## 3. Enable GitHub Pages

1. GitHub → **MacNavigato** repository → **Settings** → **Pages**.
2. **Build and deployment** → **Source: GitHub Actions**.
3. The `.github/workflows/pages.yml` workflow triggers automatically on every push to `main`.
4. Final URL: **https://<YOUR_USERNAME>.github.io/MacNavigato/**.
5. (Optional) Settings → **General** → **Features** → enable "Projects" to attach the repo/site to a GitHub Project.

## 4. Configure signing secrets (before the first release)

```bash
# Generate the key OUTSIDE the repository, e.g. %USERPROFILE%\macnavigato-keys\
python scripts/sign_update.py --generate-dev-key C:\path\outside\repo\update_signing_key.pem \
    --header src/updater/signing_public_key.h
```

⚠️ `--generate-dev-key` is for development; for production generate a unique key with
`openssl genpkey -algorithm ed25519 -out update_signing_key.pem`, then export the public part
to `src/updater/signing_public_key.h` via `--export-public-key`.

GitHub → Settings → **Secrets and variables → Actions → New repository secret**:

| Secret | Value |
|---|---|
| `MACNAVIGATO_UPDATE_SIGNING_KEY` | Ed25519 private key PEM (the workflow writes it to a temp file) |
| `MACNAVIGATO_APP_P12` / `MACNAVIGATO_APP_P12_PASSWORD` | Base64 of `Developer ID Application` `.p12` + password |
| `MACNAVIGATO_INSTALLER_P12` / `MACNAVIGATO_INSTALLER_P12_PASSWORD` | Base64 of `Developer ID Installer` `.p12` + password |

## 5. macOS legacy runner for releases

GitHub-hosted runners no longer provide Xcode compatible with 10.11. Use a
**self-hosted runner** on macOS 11 + Xcode 12.4 with `depot_tools` installed:
Settings → **Actions** → **Runners** → **New self-hosted runner** → labels
`self-hosted`, `macOS`, `legacy`.

The `build-release.yml` workflow targets `runs-on: [self-hosted, macOS, legacy]`.

## 6. Publish a downloadable release

Once the `.pkg` is built and signed:

```bash
gh release create v0.2.0 \
  dist/MacNavigato-0.2.0.pkg \
  dist/MacNavigato-0.2.0.pkg.sha256 \
  dist/release-manifest.json \
  --title "MacNavigato 0.2.0" \
  --notes "First build for macOS 10.11.6 — Chrome Root Store v46"
```

The GitHub Pages site automatically fetches the newest `.pkg` via
`https://api.github.com/repos/<owner>/MacNavigato/releases/latest`, displays its size,
SHA-256 checksum and root store revision.
