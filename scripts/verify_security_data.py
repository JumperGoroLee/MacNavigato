#!/usr/bin/env python3
"""Vérifie l'intégrité complète des données de sécurité MacNavigato."""

from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    DATA_DIR,
    canonical_digest,
    cert_not_after_utc,
    read_json,
    sha256_file,
)
from sign_update import load_public_key, verify_signature  # noqa: E402


def verify(data_dir: Path, public_key_path: Path | None, require_signature: bool) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []
    manifest = read_json(data_dir / "manifest.json")

    if manifest.get("product") != "MacNavigato":
        errors.append("Champ 'product' incorrect dans manifest.json")

    files = manifest.get("files", {})
    for name, expected in files.items():
        path = data_dir / name
        if not path.is_file():
            errors.append(f"Fichier manquant : {name}")
            continue
        actual = sha256_file(path)
        if actual != expected["sha256"]:
            errors.append(f"Empreinte SHA-256 incorrecte pour {name}")
        if path.stat().st_size != expected["size"]:
            errors.append(f"Taille incorrecte pour {name}")

    roots_pem = (data_dir / "roots.pem").read_text(encoding="ascii")
    import re

    blocks = re.findall(
        r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", roots_pem, re.DOTALL
    )
    roots_meta = read_json(data_dir / "roots.json")
    fps = []
    for pem in blocks:
        try:
            cert = x509.load_pem_x509_certificate(pem.encode("ascii"))
        except ValueError as exc:
            errors.append(f"Certificat PEM invalide : {exc}")
            continue
        fp = cert.fingerprint(hashes.SHA256()).hex()
        fps.append(fp)
        if cert_not_after_utc(cert) < datetime.now(timezone.utc):
            warnings.append(f"Racine expirée : {cert.subject.rfc4514_string()}")

    if len(fps) != manifest.get("root_count") or len(fps) != roots_meta.get("count"):
        errors.append("Nombre de racines incohérent entre roots.pem / roots.json / manifest.json")
    if set(fps) != {r["sha256"] for r in roots_meta.get("roots", [])}:
        errors.append("Liste des empreintes incohérente entre roots.pem et roots.json")
    if len(set(fps)) != len(fps):
        errors.append("Certificats dupliqués dans roots.pem")

    ct = json.loads((data_dir / "ct_log_list.json").read_text(encoding="utf-8"))
    if not ct.get("version") or not ct.get("log_list_timestamp"):
        errors.append("Liste CT invalide ou incomplète")

    expected_digest = manifest.get("canonical_payload_sha256")
    if expected_digest != canonical_digest(manifest).hex():
        errors.append("canonical_payload_sha256 incohérent avec le manifeste")

    sig_b64 = manifest.get("signature")
    if sig_b64:
        if public_key_path:
            signature = base64.b64decode(sig_b64)
            ok = verify_signature(
                load_public_key(public_key_path), bytes.fromhex(expected_digest), signature
            )
            if not ok:
                errors.append("Signature Ed25519 invalide")
        else:
            warnings.append("Signature présente mais aucune clé publique fournie (--public-key)")
    elif require_signature:
        errors.append("Manifeste non signé (--require-signature)")

    for w in warnings:
        print(f"AVERTISSEMENT : {w}")
    for e in errors:
        print(f"ERREUR : {e}", file=sys.stderr)
    if not errors:
        print(f"OK : {len(fps)} racines, {len(files)} fichiers, manifeste valide")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--public-key", type=Path, default=None)
    parser.add_argument("--require-signature", action="store_true")
    args = parser.parse_args()
    return 1 if verify(args.data_dir, args.public_key, args.require_signature) else 0


if __name__ == "__main__":
    raise SystemExit(main())
