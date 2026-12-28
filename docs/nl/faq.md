# FAQ — MacNavigato

[🇫🇷 Français](../faq.md) · [🇬🇧 English](../en/faq.md) · [🇳🇱 Nederlands](faq.md) · [🇸🇦 العربية](../ar/faq.md)

### Vervangt MacNavigato Safari?
Nee. Het herstelt de TLS-validatie voor *de eigen* verbindingen. Safari blijft de bevroren systeem-Sleutelhanger van 10.11.6 gebruiken. Om ook Safari te herstellen installeert het optionele `sudo ./scripts/install_roots_10_11.sh` recente roots in de systeem-Sleutelhanger (met back-up en `--uninstall` om terug te draaien).

### Waarom een `.pkg` in plaats van een losse `.app`?
Het `.pkg` controleert vóór de installatie de macOS-versie, plaatst de app in `/Applications`, voert `preinstall`/`postinstall`-scripts uit en kan worden ondertekend met `Developer ID Installer` — onmisbaar voor een nette distributie op 10.11.6.

### Werkt het op macOS 10.9 / 10.10?
Ja, via `./scripts/build.sh --target=10.9` of `--target=10.10`, met enkele legacy-beperkingen in UI en GPU die van de Chromium-fork komen. Het voornaamste geteste doel blijft **10.11.6 (15G22010)**.

### En op macOS 10.15+?
Het `.pkg` blokkeert installatie boven 10.14 bewust (`distribution.xml`). Op die systemen is officiële Chrome/Chromium beter.

### Waarom niet direct de nieuwste Chromium gebruiken?
Chromium beëindigde de ondersteuning voor 10.11/10.12 in **M104**. De fork `blueboxd/chromium-legacy` onderhoudt compatibiliteitspatches voor 10.7–10.14; daarop bouwen we voort in plaats van een onhoudbare handmatige backport te proberen.

### Is het `.pkg` genotariseerd door Apple?
Nee: notarisatie is noch vereist noch van toepassing op 10.11.6. Het pakket is ondertekend met een `Developer ID Installer`-certificaat en te controleren met `pkgutil --check-signature`.

### Wat gebeurt er als een rootupdate beschadigd is?
De Ed25519-handtekening en de SHA-256-vingerafdruk van `roots.pem` worden vóór het laden geverifieerd. Bij een fout blijft de vorige opslag actief (**atomische rollback**).

### Zullen certificaten van mijn bedrijf / MITM-proxy breken?
Nee: `SecTrustSetAnchorCertificatesOnly(trust, false)` behoudt roots in de Sleutelhanger en mTLS-clientcertificaten blijven bruikbaar.

### Waar download ik de nieuwste versie?
Op de GitHub Pages-site van het project (link in `site/config.js`), die GitHub Releases raadpleegt en de SHA-256 van het `.pkg` toont.

### Kan ik vanaf Windows of Linux bouwen?
Niet voor het `.pkg` (Apple-tools vereist), maar wel voor de Python-scripts voor beveiligingsgegevens, de tests en de GitHub Pages-site — zoals deze repository aantoont.
