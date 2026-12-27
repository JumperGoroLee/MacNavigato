#!/usr/bin/env python3
"""Prépare les artefacts téléchargeables d'une release MacNavigato.

Produit :
  * <pkg>.sha256            : somme SHA-256 du .pkg
  * release-manifest.json   : métadonnées consommées par le site GitHub Pages
  * update-payload.bin       : (optionnel) archive signée des données de sécurité

Usage :
  python scripts/make_release.py --pkg dist/MacNavigato-0.1.0.pkg --tag v0.1.0
  python scripts/make_release.py --pkg dist/MacNavigato-0.1.0.pkg --tag v0.1.0 \
      --key /chemin/hors-depot/update_signing_key.pem --update-payload
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA_DIR, canonical_digest, read_json, sha256_file, utc_now_iso, write_json  # noqa: E402
from sign_update import sign_manifest  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pkg", type=Path, required=True)
    parser.add_argument("--tag", type=str, default="v0.1.0")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--key", type=Path, default=None)
    parser.add_argument("--update-payload", action="store_true")
    args = parser.parse_args()

    pkg = args.pkg.resolve()
    if not pkg.is_file():
        raise SystemExit(f".pkg introuvable : {pkg}")
    out = args.out or pkg.parent
    out.mkdir(parents=True, exist_ok=True)

    digest = sha256_file(pkg)
    size = pkg.stat().st_size
    (out / f"{pkg.name}.sha256").write_text(f"{digest}  {pkg.name}\n", encoding="ascii")

    sec_manifest = read_json(DATA_DIR / "manifest.json")
    release = {
        "product": "MacNavigato",
        "tag": args.tag,
        "generated_at": utc_now_iso(),
        "minimum_macos": "10.11.6",
        "architecture": "x86_64",
        "package": {
            "filename": pkg.name,
            "sha256": digest,
            "size": size,
        },
        "security_data": {
            "root_count": sec_manifest.get("root_count"),
            "chrome_root_store_version": sec_manifest.get("sources", {})
            .get("chrome_root_store", {})
            .get("version"),
            "ct_log_list_version": sec_manifest.get("sources", {})
            .get("ct_log_list", {})
            .get("version"),
            "manifest_sha256": sha256_file(DATA_DIR / "manifest.json"),
        },
        "signature": None,
    }

    if args.key and args.key.is_file():
        signed_manifest = json.loads(json.dumps(sec_manifest))
        sig = sign_manifest(DATA_DIR / "manifest.json", signed_manifest, args.key)
        release["security_data"]["manifest_sha256"] = sha256_file(DATA_DIR / "manifest.json")
        release["signature"] = base64.b64encode(sig).decode("ascii")
        if args.update_payload:
            payload = out / "update-payload.bin"
            with zipfile.ZipFile(payload, "w", zipfile.ZIP_DEFLATED) as zf:
                for name in ("roots.pem", "roots.json", "ct_log_list.json", "manifest.json", "manifest.sig"):
                    f = DATA_DIR / name
                    if f.is_file():
                        zf.write(f, arcname=name)
            (out / f"{payload.name}.sha256").write_text(
                f"{sha256_file(payload)}  {payload.name}\n", encoding="ascii"
            )
            release["update_payload"] = {
                "filename": payload.name,
                "sha256": sha256_file(payload),
                "size": payload.stat().st_size,
            }

    write_json(out / "release-manifest.json", release)
    print(f"Release {args.tag} prête : {pkg.name} ({size:,} octets, SHA-256 {digest})")
    print(f"Artefacts dans {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
