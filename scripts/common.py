#!/usr/bin/env python3
"""Fonctions partagées par les scripts de sécurité MacNavigato."""

from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "security"
TESTS_DIR = REPO_ROOT / "tests"

CHROME_ROOT_BASE = (
    "https://raw.githubusercontent.com/chromium/chromium/main/"
    "net/data/ssl/chrome_root_store/"
)
CT_LOG_LIST_URL = "https://www.gstatic.com/ct/log_list/v3/log_list.json"
HSTS_PRELOAD_URL = (
    "https://raw.githubusercontent.com/chromium/chromium/main/"
    "net/http/transport_security_state_static.json"
)
MOZILLA_CA_BUNDLE_URL = "https://curl.se/ca/cacert.pem"

USER_AGENT = "MacNavigato-SecurityData/0.1 (+https://github.com/JumperGoroLee/MacNavigato)"
PEM_BLOCK_RE = re.compile(
    r"-----BEGIN CERTIFICATE-----\s*(.*?)\s*-----END CERTIFICATE-----",
    re.DOTALL,
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def cert_not_before_utc(cert):
    """Compatible cryptography 41 (<42) et 42+."""
    value = getattr(cert, "not_valid_before_utc", None)
    return value if value is not None else cert.not_valid_before.replace(tzinfo=timezone.utc)


def cert_not_after_utc(cert):
    """Compatible cryptography 41 (<42) et 42+."""
    value = getattr(cert, "not_valid_after_utc", None)
    return value if value is not None else cert.not_valid_after.replace(tzinfo=timezone.utc)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, timeout: int = 30, retries: int = 3) -> bytes:
    """Télécharge une ressource avec retries et en-tête User-Agent."""
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status} pour {url}")
                return resp.read()
        except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)
    raise RuntimeError(f"Échec du téléchargement de {url} après {retries} essais : {last_error}")


def extract_pem_blocks(text: str) -> list[str]:
    """Extrait les blocs PEM 'BEGIN CERTIFICATE' d'un texte (texte OpenSSL inclus)."""
    blocks = []
    for match in PEM_BLOCK_RE.finditer(text):
        body = "\n".join(line.strip() for line in match.group(1).splitlines() if line.strip())
        blocks.append(
            "-----BEGIN CERTIFICATE-----\n"
            + body
            + "\n-----END CERTIFICATE-----\n"
        )
    return blocks


def canonical_payload(manifest: dict) -> bytes:
    """Représentation canonique signée (sans 'signature' ni son propre digest)."""
    unsigned = {
        k: v
        for k, v in manifest.items()
        if k not in ("signature", "canonical_payload_sha256")
    }
    return json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def canonical_digest(manifest: dict) -> bytes:
    return hashlib.sha256(canonical_payload(manifest)).digest()


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
