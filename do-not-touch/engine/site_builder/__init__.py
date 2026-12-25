"""Workspace by Emlen static site components.

The design code for each page section lives under ``do-not-touch/source/dynamic/`` (the
client-editable design tree), imported by the engine as the top-level
``dynamic`` package. Adding ``do-not-touch/source/`` to the import path here lets the page
composers build each page by calling those per-section design modules.
"""
import sys
from pathlib import Path

_MASTER = Path(__file__).resolve().parents[3] / "do-not-touch" / "source"
if str(_MASTER) not in sys.path:
    sys.path.insert(0, str(_MASTER))
