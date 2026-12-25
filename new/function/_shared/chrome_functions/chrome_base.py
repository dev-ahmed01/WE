"""Shared design-system imports for the chrome (nav + footer) element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, TYPE, SPACING, BUTTONS, button_record  # noqa: E402

__all__ = ["COLORS", "TYPE", "SPACING", "BUTTONS", "button_record"]
