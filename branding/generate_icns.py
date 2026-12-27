#!/usr/bin/env python3
"""Génère MacNavigato.icns depuis app_icon.svg (nécessite macOS : sips + iconutil).

Sur macOS :
  python3 branding/generate_icns.py
Puis copier MacNavigato.icns dans le bundle .app avant codesign/package.sh.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BRANDING = Path(__file__).resolve().parent
SIZES = [16, 32, 64, 128, 256, 512, 1024]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> int:
    if sys.platform != "darwin":
        raise SystemExit("Génération .icns possible uniquement sur macOS (sips/iconutil)")
    svg = BRANDING / "app_icon.svg"
    iconset = BRANDING / "MacNavigato.iconset"
    if iconset.exists():
        shutil.rmtree(iconset)
    iconset.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        base_png = Path(tmp) / "icon_1024.png"
        run(["sips", "-s", "format", "png", "-z", "1024", "1024", str(svg), "--out", str(base_png)])
        for size in SIZES:
            run(["sips", "-z", str(size), str(size), str(base_png), "--out",
                 str(iconset / f"icon_{size}x{size}.png")])
            if size <= 512:
                run(["sips", "-z", str(size * 2), str(size * 2), str(base_png), "--out",
                     str(iconset / f"icon_{size}x{size}@2x.png")])
    out = BRANDING / "MacNavigato.icns"
    run(["iconutil", "-c", "icns", str(iconset), "-o", str(out)])
    shutil.rmtree(iconset)
    print(f"Icône générée : {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
