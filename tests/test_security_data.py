#!/usr/bin/env python3
"""Tests d'intégrité et de sécurité des données MacNavigato."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from common import DATA_DIR, canonical_digest, sha256_file  # noqa: E402
from sign_update import sign_manifest  # noqa: E402
from verify_security_data import verify  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
DEV_KEY = FIXTURES / "dev_signing_key.pem"
DEV_PUB = FIXTURES / "dev_signing_key.pub"


class TestSecurityData(unittest.TestCase):
    def test_committed_bundle_integrity(self):
        self.assertEqual(verify(DATA_DIR, None, require_signature=False), [])

    def test_isrg_roots_present(self):
        """Vérifie que le problème 10.11.6 (Let's Encrypt) est bien couvert."""
        roots = json.loads((DATA_DIR / "roots.json").read_text(encoding="utf-8"))
        subjects = " | ".join(r["subject"] for r in roots["roots"])
        self.assertIn("ISRG Root X1", subjects)
        self.assertIn("ISRG Root X2", subjects)

    def test_all_pem_valid(self):
        pem = (DATA_DIR / "roots.pem").read_text(encoding="ascii")
        import re

        blocks = re.findall(
            r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", pem, re.DOTALL
        )
        self.assertGreaterEqual(len(blocks), 90)
        fps = set()
        for b in blocks:
            cert = x509.load_pem_x509_certificate(b.encode("ascii"))
            fps.add(cert.fingerprint(hashes.SHA256()).hex())
        self.assertEqual(len(fps), len(blocks), "certificats dupliqués")

    def test_sign_verify_roundtrip_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "security"
            shutil.copytree(DATA_DIR, copy)
            manifest = json.loads((copy / "manifest.json").read_text(encoding="utf-8"))
            sig = sign_manifest(copy / "manifest.json", manifest, DEV_KEY)
            self.assertEqual(len(sig), 64)
            self.assertEqual(verify(copy, DEV_PUB, require_signature=True), [])

            # Altération du bundle de racines -> détectée
            pem = copy / "roots.pem"
            pem.write_text(pem.read_text(encoding="ascii") + "\n", encoding="ascii")
            self.assertTrue(verify(copy, DEV_PUB, require_signature=True))

            # Restauration + altération de la signature -> détectée
            shutil.copy2(DATA_DIR / "roots.pem", pem)
            manifest = json.loads((copy / "manifest.json").read_text(encoding="utf-8"))
            manifest["signature"] = "A" * 88
            (copy / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertTrue(verify(copy, DEV_PUB, require_signature=True))

    def test_canonical_digest_stability(self):
        m = {"a": 1, "b": {"c": 2, "d": 3}}
        a = canonical_digest(m)
        b = canonical_digest({"b": {"d": 3, "c": 2}, "a": 1, "signature": "xxx"})
        self.assertEqual(a, b)

    def test_dev_key_is_ed25519(self):
        key = serialization.load_pem_private_key(DEV_KEY.read_bytes(), password=None)
        self.assertIsInstance(key, Ed25519PrivateKey)

    def test_make_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp) / "MacNavigato-0.1.0.pkg"
            pkg.write_bytes(b"FAKE PKG FOR UNIT TEST")
            cmd = [
                sys.executable,
                str(ROOT / "scripts" / "make_release.py"),
                "--pkg", str(pkg),
                "--tag", "v0.1.0",
                "--out", tmp,
                "--key", str(DEV_KEY),
                "--update-payload",
            ]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            manifest = json.loads((Path(tmp) / "release-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["package"]["sha256"], sha256_file(pkg))
            self.assertEqual(manifest["security_data"]["root_count"], 95)
            self.assertIn("update_payload", manifest)
            self.assertTrue((Path(tmp) / "update-payload.bin.sha256").is_file())


if __name__ == "__main__":
    unittest.main()
