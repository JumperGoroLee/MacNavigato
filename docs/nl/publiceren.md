# MacNavigato publiceren op GitHub + GitHub Pages activeren

[🇫🇷 Français](../publier.md) · [🇬🇧 English](../en/publish.md) · [🇳🇱 Nederlands](publiceren.md) · [🇸🇦 العربية](../ar/publish.md)

## 1. Repository aanmaken en project pushen

Vanuit `C:\Users\lazar\MacNavigato` (of uw clone):

```bash
git init
git add .
git commit -m "MacNavigato 0.1.0: basis, ondertekende rootopslag, CI en GitHub Pages"
git branch -M main
```

Maak een lege **publieke** repository `MacNavigato` aan op https://github.com/new
(of met GitHub CLI: `gh repo create MacNavigato --public --source=. --remote=origin`).

Daarna:

```bash
git remote add origin git@github.com:<UW_GEBRUIKERSNAAM>/MacNavigato.git
git push -u origin main
```

> Als uw SSH-sleutel nog niet aan uw GitHub-account is gekoppeld:
> `cat ~/.ssh/id_ed25519.pub` → GitHub → Settings → SSH and GPG keys → New SSH key.

## 2. Site aanpassen aan uw gebruikersnaam

Bewerk `site/config.js`:

```js
window.MACNAVIGATO_CONFIG = {
  owner: "<UW_GEBRUIKERSNAAM>",
  repo: "MacNavigato",
  ...
};
```

Daarna `git add site/config.js && git commit -m "Config site" && git push`.

## 3. GitHub Pages activeren

1. GitHub → repository **MacNavigato** → **Settings** → **Pages**.
2. **Build and deployment** → **Source: GitHub Actions**.
3. De workflow `.github/workflows/pages.yml` start automatisch bij elke push naar `main`.
4. Uiteindelijke URL: **https://<UW_GEBRUIKERSNAAM>.github.io/MacNavigato/**.
5. (Optioneel) Settings → **General** → **Features** → activeer «Projects» om de repository/site aan een GitHub Project te koppelen.

## 4. Ondertekensleutels configureren (vóór de eerste release)

```bash
# Genereer de sleutel BUITEN de repository, bijvoorbeeld in %USERPROFILE%\macnavigato-keys\
python scripts/sign_update.py --generate-dev-key C:\pad\buiten\repo\update_signing_key.pem \
    --header src/updater/signing_public_key.h
```

⚠️ `--generate-dev-key` is voor ontwikkeling; voor productie maakt u een unieke sleutel met
`openssl genpkey -algorithm ed25519 -out update_signing_key.pem` en exporteert u het publieke deel
naar `src/updater/signing_public_key.h` via `--export-public-key`.

GitHub → Settings → **Secrets and variables → Actions → New repository secret**:

| Secret | Waarde |
|---|---|
| `MACNAVIGATO_UPDATE_SIGNING_KEY` | Ed25519-privésleutel in PEM (de workflow schrijft naar een tijdelijk bestand) |
| `MACNAVIGATO_APP_P12` / `MACNAVIGATO_APP_P12_PASSWORD` | Base64 van `Developer ID Application` `.p12` + wachtwoord |
| `MACNAVIGATO_INSTALLER_P12` / `MACNAVIGATO_INSTALLER_P12_PASSWORD` | Base64 van `Developer ID Installer` `.p12` + wachtwoord |

## 5. macOS-legacy runner voor releases

GitHub-hosted runners bieden geen Xcode meer dat met 10.11 compatibel is. Gebruik een
**self-hosted runner** op macOS 11 + Xcode 12.4 met `depot_tools` geïnstalleerd:
Settings → **Actions** → **Runners** → **New self-hosted runner** → labels
`self-hosted`, `macOS`, `legacy`.

De workflow `build-release.yml` gebruikt `runs-on: [self-hosted, macOS, legacy]`.

## 6. Een downloadbare release publiceren

Zodra het `.pkg` gebouwd en ondertekend is:

```bash
gh release create v0.2.0 \
  dist/MacNavigato-0.2.0.pkg \
  dist/MacNavigato-0.2.0.pkg.sha256 \
  dist/release-manifest.json \
  --title "MacNavigato 0.2.0" \
  --notes "Eerste build voor macOS 10.11.6 — Chrome Root Store v46"
```

De GitHub Pages-site haalt automatisch het nieuwste `.pkg` op via
`https://api.github.com/repos/<owner>/MacNavigato/releases/latest` en toont grootte,
SHA-256-controlesom en revisie van de rootopslag.
