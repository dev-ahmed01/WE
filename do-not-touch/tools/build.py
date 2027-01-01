#!/usr/bin/env python3
"""Stable build command used locally, in GitHub Actions and on Contabo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "do-not-touch" / "engine"))
from site_builder.pipeline import main

if __name__ == "__main__":
    main()
