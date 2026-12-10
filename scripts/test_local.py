#!/usr/bin/env python3
"""Test rapido locale senza rete: genera e valida tutto in una cartella tmp."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "playlist"
        r = subprocess.run(
            [sys.executable, "-m", "src.main", "--offline", "--out", str(out)],
            cwd=ROOT, capture_output=True, text=True,
        )
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        if r.returncode != 0:
            print("FALLITO: build offline")
            return 1
        v = subprocess.run(
            [sys.executable, "scripts/validate_streams.py",
             "--playlist", str(out / "italy.m3u"),
             "--xmltv", str(out / "italy.xmltv.xml")],
            cwd=ROOT, capture_output=True, text=True,
        )
        print(v.stdout)
        print("OK: test locale superato" if v.returncode == 0 else "FALLITO: validazione")
        return v.returncode


if __name__ == "__main__":
    raise SystemExit(main())
