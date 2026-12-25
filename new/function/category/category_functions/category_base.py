"""Shared design-system imports and helpers for category element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402


__all__ = [
    "COLORS",
    "button_record",
]
