#!/usr/bin/env python3
"""Signature Ed25519 des manifestes de données de sécurité MacNavigato.

La clé privée ne doit JAMAIS être versionnée : elle est fournie par le secret
GitHub Actions MACNAVIGATO_UPDATE_SIGNING_KEY (ou --key en local hors dépôt).
La vérification côté navigateur est faite en C++ avec BoringSSL
(EVP_DigestVerify) — voir src/updater/signature_verifier.cc.
"""

from __future__ import annotations

import argparse
import base64
import os
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import canonical_digest, read_json, write_json  # noqa: E402


def load_private_key(path: Path) -> Ed25519PrivateKey:
    key = serialization.load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise TypeError("La clé de signature doit être Ed25519")
    return key


def load_public_key(path: Path) -> Ed25519PublicKey:
    key = serialization.load_pem_public_key(path.read_bytes())
    if not isinstance(key, Ed25519PublicKey):
        raise TypeError("La clé publique doit être Ed25519")
    return key


def sign_digest(key: Ed25519PrivateKey, digest: bytes) -> bytes:
    return key.sign(digest)


def verify_signature(public_key: Ed25519PublicKey, digest: bytes, signature: bytes) -> bool:
    try:
        public_key.verify(signature, digest)
        return True
    except InvalidSignature:
        return False


def sign_manifest(manifest_path: Path, manifest: dict, key_path: Path) -> bytes:
    key = load_private_key(key_path)
    signature = sign_digest(key, canonical_digest(manifest))
    manifest["signature"] = base64.b64encode(signature).decode("ascii")
    write_json(manifest_path, manifest)
    manifest_path.with_suffix(".sig").write_bytes(signature)
    return signature


def export_public_header(public_key: Ed25519PublicKey, out: Path, dev: bool = False) -> None:
    raw = public_key.public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    arr = ", ".join(f"0x{b:02x}" for b in raw)
    banner = (
        "// CLÉ DE DÉVELOPPEMENT UNIQUEMENT — ne pas utiliser en production.\n"
        "// En production, régénérer avec la clé publique du secret CI via :\n"
        "//   python scripts/sign_update.py --export-public-key <secret.pub> --header ...\n"
        if dev
        else "// Clé publique de signature des mises à jour MacNavigato (32 octets Ed25519).\n"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        banner
        + "#ifndef MACNAVIGATO_SIGNING_PUBLIC_KEY_H_\n"
        + "#define MACNAVIGATO_SIGNING_PUBLIC_KEY_H_\n\n"
        + "#include <cstdint>\n\n"
        + "namespace macnavigato {\n"
        + f"inline constexpr uint8_t kUpdateSigningPublicKey[32] = {{{arr}}};\n"
        + "}  // namespace macnavigato\n\n"
        + "#endif  // MACNAVIGATO_SIGNING_PUBLIC_KEY_H_\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/security/manifest.json"))
    parser.add_argument("--key", type=Path, default=None)
    parser.add_argument("--generate-dev-key", type=Path, default=None,
                        help="Génère une paire de clés de TEST uniquement")
    parser.add_argument("--export-public-key", type=Path, default=None)
    parser.add_argument("--header", type=Path, default=None)
    args = parser.parse_args()

    if args.generate_dev_key:
        priv = args.generate_dev_key
        pub = priv.with_suffix(".pub")
        if priv.exists():
            raise SystemExit(f"Refuse d'écraser {priv}")
        key = Ed25519PrivateKey.generate()
        priv.write_bytes(
            key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        pub.write_bytes(
            key.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )
        print(f"Clé de TEST générée : {priv} / {pub} (NE PAS UTILISER EN PRODUCTION)")
        if args.header:
            export_public_header(key.public_key(), args.header, dev=True)
        return 0

    if args.export_public_key:
        pub = load_public_key(args.export_public_key)
        if args.header:
            export_public_header(pub, args.header, dev=False)
            print(f"En-tête écrit : {args.header}")
        else:
            print(
                pub.public_bytes(
                    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
                ).decode("ascii")
            )
        return 0

    key_path = args.key or (Path(os.environ["MACNAVIGATO_UPDATE_SIGNING_KEY"])
                            if "MACNAVIGATO_UPDATE_SIGNING_KEY" in os.environ else None)
    if key_path is None or not key_path.exists():
        raise SystemExit("Clé privée absente : --key ou MACNAVIGATO_UPDATE_SIGNING_KEY")
    manifest = read_json(args.manifest)
    sig = sign_manifest(args.manifest, manifest, key_path)
    print(f"Manifest signé : {args.manifest} ({base64.b64encode(sig).decode('ascii')[:24]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
