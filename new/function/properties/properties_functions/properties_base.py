"""Shared design-system imports and helpers for properties element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402


def _highlight_card(label):
    return {"element": "Highlight card — %r" % label,
            "selector": ".we-quadrant-highlights .highlight-card",
            "html": '<article class="highlight-card"><h3>%s</h3><p>Copy</p></article>' % label,
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "accent": COLORS["red"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["property_page_highlight_card_05_HoverLift"]}

__all__ = [
    "COLORS",
    "button_record",
    "_highlight_card",
]
