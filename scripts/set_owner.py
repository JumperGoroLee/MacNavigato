#!/usr/bin/env python3
"""Remplace le pseudo GitHub par défaut (JumperGoroLee) dans tout le dépôt.

Usage : python scripts/set_owner.py <votre-pseudo-github>
"""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OWNER = "JumperGoroLee"
EXTS = {".js", ".html", ".md", ".py", ".yml", ".json", ".xml", ".css"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner", help="Votre pseudo GitHub (ex: lazar)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    owner = args.owner.strip().strip("/")
    if not owner or not all(c.isalnum() or c in "-_" for c in owner):
        raise SystemExit("Pseudo GitHub invalide")

    changed = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in EXTS:
            continue
        if ".git" in path.parts or "tests" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if DEFAULT_OWNER not in text:
            continue
        changed.append(str(path.relative_to(ROOT)))
        if not args.dry_run:
            path.write_text(text.replace(DEFAULT_OWNER, owner), encoding="utf-8", newline="\n")

    print(("SIMULATION — " if args.dry_run else "") + f"{len(changed)} fichiers modifiés :")
    for name in changed:
        print("  -", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
