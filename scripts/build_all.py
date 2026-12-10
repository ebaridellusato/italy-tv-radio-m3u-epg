#!/usr/bin/env python3
"""Scorciatoia: genera playlist + guida come fa GitHub Actions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.main import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
