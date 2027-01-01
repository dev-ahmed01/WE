#!/usr/bin/env python3
"""Stable build command used locally, in GitHub Actions and on Contabo."""
import sys
from pathlib import Path

# CI executes this from do-not-touch/tools; Docker copies it to /site/tools.
# Both entrypoints must resolve the same canonical package.
base = Path(__file__).resolve().parents[1]
engine = base / "do-not-touch" / "engine"
if not engine.is_dir():
    engine = base / "engine"
sys.path.insert(0, str(engine))
from site_builder.pipeline import main

if __name__ == "__main__":
    main()
