#!/usr/bin/env python3
"""Régénère les données de sécurité MacNavigato à partir des sources officielles.

Sources (vérifiées par empreinte croisée) :
  * Chrome Root Store  : root_store.certs + root_store.textproto (+ root_store.md)
  * Liste CT v3        : https://www.gstatic.com/ct/log_list/v3/log_list.json
  * HSTS preload       : optionnel (--include-hsts), ~11 Mo, non versionné par défaut
  * Mozilla CA Bundle  : repli (--fallback-mozilla) si Chromium est indisponible

Le manifeste produit est signé si --key est fourni (ou MACNAVIGATO_UPDATE_SIGNING_KEY
est défini), sinon le champ "signature" reste null et sign_update.py s'en charge en CI.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    CHROME_ROOT_BASE,
    CT_LOG_LIST_URL,
    canonical_digest,
    DATA_DIR,
    HSTS_PRELOAD_URL,
    MOZILLA_CA_BUNDLE_URL,
    REPO_ROOT,
    extract_pem_blocks,
    fetch,
    read_json,
    sha256_bytes,
    sha256_file,
    utc_now_iso,
    cert_not_before_utc,
    cert_not_after_utc,
    write_json,
)


def parse_textproto(text: str) -> tuple[int | None, list[dict]]:
    """Lit version_major et les trust_anchors du root_store.textproto."""
    import re

    version_match = re.search(r"^version_major:\s*(\d+)", text, re.MULTILINE)
    version = int(version_match.group(1)) if version_match else None
    anchors: list[dict] = []
    for block in re.split(r"(?=^trust_anchors\s*\{)", text, flags=re.MULTILINE):
        if not block.lstrip().startswith("trust_anchors"):
            continue
        h = re.search(r'sha256_hex:\s*"([0-9a-fA-F]{64})"', block)
        rid = re.search(r"crs_root_id:\s*(\d+)", block)
        oids = re.findall(r'ev_policy_oids:\s*"([^"]+)"', block)
        if h:
            anchors.append(
                {
                    "sha256": h.group(1).lower(),
                    "crs_root_id": int(rid.group(1)) if rid else None,
                    "ev_policy_oids": oids,
                }
            )
    return version, anchors


def parse_root_store_md(text: str) -> dict[str, dict]:
    """Lit le tableau SHA256 | Subject | NotBefore | NotAfter de root_store.md."""
    rows: dict[str, dict] = {}
    for line in text.splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4 or not all(parts):
            continue
        digest, subject, not_before, not_after = parts
        if len(digest) != 64 or not all(c in "0123456789abcdefABCDEF" for c in digest):
            continue
        rows[digest.lower()] = {
            "subject": subject,
            "not_before": not_before,
            "not_after": not_after,
        }
    return rows


def build_roots(pem_blocks: list[str], anchor_meta: dict[str, dict]) -> tuple[str, list[dict]]:
    """Valide chaque PEM, calcule son empreinte SHA-256 et enrichit les métadonnées."""
    entries: list[dict] = []
    seen: set[str] = set()
    for pem in pem_blocks:
        cert = x509.load_pem_x509_certificate(pem.encode("ascii"))
        fp = cert.fingerprint(hashes.SHA256()).hex()
        if fp in seen:
            continue
        seen.add(fp)
        meta = anchor_meta.get(fp, {})
        entries.append(
            {
                "sha256": fp,
                "subject": cert.subject.rfc4514_string(),
                "not_before": cert_not_before_utc(cert).date().isoformat(),
                "not_after": cert_not_after_utc(cert).date().isoformat(),
                "crs_root_id": meta.get("crs_root_id"),
                "ev_policy_oids": meta.get("ev_policy_oids", []),
            }
        )
    entries.sort(key=lambda e: e["sha256"])
    by_fp: dict[str, str] = {}
    for pem in pem_blocks:
        cert = x509.load_pem_x509_certificate(pem.encode("ascii"))
        by_fp[cert.fingerprint(hashes.SHA256()).hex()] = pem
    bundle = "".join(
        f"# MacNavigato root {e['sha256']}\n{by_fp[e['sha256']]}" for e in entries
    )
    return bundle, entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DATA_DIR, help="Dossier de sortie")
    parser.add_argument("--key", type=Path, default=None, help="Clé privée Ed25519 de signature")
    parser.add_argument("--include-hsts", action="store_true", help="Inclure la liste HSTS (~11 Mo)")
    parser.add_argument(
        "--fallback-mozilla",
        action="store_true",
        help="Utiliser le bundle Mozilla si le Chrome Root Store est indisponible",
    )
    args = parser.parse_args()

    anchor_meta: dict[str, dict] = {}
    sources: dict = {}
    try:
        certs_text = fetch(CHROME_ROOT_BASE + "root_store.certs").decode("utf-8", "replace")
        proto_text = fetch(CHROME_ROOT_BASE + "root_store.textproto").decode("utf-8", "replace")
        md_text = fetch(CHROME_ROOT_BASE + "root_store.md").decode("utf-8", "replace")

        crs_version, anchors = parse_textproto(proto_text)
        md_rows = parse_root_store_md(md_text)
        for a in anchors:
            anchor_meta[a["sha256"]] = {**md_rows.get(a["sha256"], {}), **a}

        declared = {a["sha256"] for a in anchors}
        pem_blocks = extract_pem_blocks(certs_text)
        extracted = {
            x509.load_pem_x509_certificate(p.encode("ascii"))
            .fingerprint(hashes.SHA256())
            .hex()
            for p in pem_blocks
        }
        missing = declared - extracted
        if missing:
            raise RuntimeError(f"{len(missing)} racines déclarées absentes de root_store.certs")
        if not declared:
            raise RuntimeError("root_store.textproto ne contient aucune racine")

        bundle, entries = build_roots(pem_blocks, anchor_meta)
        sources["chrome_root_store"] = {
            "version": crs_version,
            "textproto_sha256": sha256_bytes(proto_text.encode("utf-8")),
            "certs_sha256": sha256_bytes(certs_text.encode("utf-8")),
            "mode": "chrome_root_store",
        }
        print(f"Chrome Root Store v{crs_version} : {len(entries)} racines vérifiées")
    except Exception as exc:  # noqa: BLE001
        if not args.fallback_mozilla:
            raise
        print(f"Chrome Root Store indisponible ({exc}) ; repli sur Mozilla CA Bundle", file=sys.stderr)
        mozilla = fetch(MOZILLA_CA_BUNDLE_URL).decode("ascii")
        pem_blocks = extract_pem_blocks(mozilla)
        bundle, entries = build_roots(pem_blocks, {})
        sources["chrome_root_store"] = {
            "version": None,
            "mozilla_bundle_sha256": sha256_bytes(mozilla.encode("ascii")),
            "mode": "mozilla_fallback",
        }
        print(f"Mozilla CA Bundle : {len(entries)} racines")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "roots.pem").write_text(bundle, encoding="ascii")
    write_json(args.out / "roots.json", {"count": len(entries), "roots": entries})

    ct_raw = fetch(CT_LOG_LIST_URL)
    ct_json = json.loads(ct_raw.decode("utf-8"))
    (args.out / "ct_log_list.json").write_bytes(ct_raw)
    sources["ct_log_list"] = {
        "version": ct_json.get("version"),
        "timestamp": ct_json.get("log_list_timestamp"),
        "sha256": sha256_bytes(ct_raw),
    }
    print(f"Liste CT v{ct_json.get('version')} ({ct_json.get('log_list_timestamp')})")

    files = {}
    for name in ("roots.pem", "roots.json", "ct_log_list.json"):
        path = args.out / name
        files[name] = {"sha256": sha256_file(path), "size": path.stat().st_size}

    if args.include_hsts:
        raw = fetch(HSTS_PRELOAD_URL, timeout=60)
        (args.out / "hsts_preload.json").write_bytes(raw)
        files["hsts_preload.json"] = {
            "sha256": sha256_bytes(raw),
            "size": len(raw),
        }
        sources["hsts_preload"] = {"sha256": sha256_bytes(raw)}

    manifest = {
        "product": "MacNavigato",
        "schema_version": 1,
        "generated_at": utc_now_iso(),
        "root_count": len(entries),
        "sources": sources,
        "files": files,
        "canonical_payload_sha256": "",
        "signature": None,
    }
    manifest["canonical_payload_sha256"] = canonical_digest(manifest).hex()

    key_path = args.key
    if key_path is None:
        env_key = __import__("os").environ.get("MACNAVIGATO_UPDATE_SIGNING_KEY")
        if env_key:
            key_path = Path(env_key)
    if key_path and key_path.exists():
        from sign_update import sign_manifest  # noqa: E402

        sign_manifest(args.out / "manifest.json", manifest, key_path)
    else:
        write_json(args.out / "manifest.json", manifest)
        print("Manifest non signé (fournir --key en production)")

    site_status = REPO_ROOT / "site" / "data-status.json"
    if site_status.parent.is_dir():
        crs = sources.get("chrome_root_store", {})
        ct = sources.get("ct_log_list", {})
        write_json(
            site_status,
            {
                "product": "MacNavigato",
                "generated_at": manifest["generated_at"],
                "root_count": len(entries),
                "chrome_root_store_version": crs.get("version"),
                "ct_log_list_version": ct.get("version"),
                "ct_log_list_timestamp": ct.get("timestamp"),
                "manifest_sha256": sha256_file(args.out / "manifest.json"),
                "signed": manifest["signature"] is not None,
            },
        )

    print(f"Écrit dans {args.out} : {len(entries)} racines, {len(files)} fichiers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
