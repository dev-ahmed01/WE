"""Shared imports + solution-specific helpers for solution element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
solution-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


__all__ = _eb.__all__
