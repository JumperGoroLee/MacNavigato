# Données de sécurité — MacNavigato

Fichiers **générés automatiquement** par `scripts/update_security_data.py` :

| Fichier | Contenu |
|---|---|
| `roots.pem` | Chrome Root Store (PEM), source de vérité des ancres de confiance |
| `roots.json` | Métadonnées X.509 : empreinte SHA-256, subject, validité, `crs_root_id`, EV OIDs |
| `ct_log_list.json` | Liste v3 des journaux Certificate Transparency (Google) |
| `manifest.json` | Empreintes de tous les fichiers + `canonical_payload_sha256` + `signature` Ed25519 |

Ne pas modifier à la main. Pour régénérer :

```bash
pip install -r requirements.txt
python scripts/update_security_data.py
python scripts/verify_security_data.py
```

En release, le manifeste est signé par la CI avec le secret
`MACNAVIGATO_UPDATE_SIGNING_KEY` ; la clé publique correspondante est compilée dans
`src/updater/signing_public_key.h`. Le dépôt ne contient **aucune clé privée de production**.
