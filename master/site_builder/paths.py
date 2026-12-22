"""Canonical project paths shared by every builder package."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(os.environ.get("EMLEN_SRC", ROOT / "source"))
