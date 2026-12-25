"""Shared imports + properties-specific helpers for properties element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
properties-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _highlight_card(label):
    """Highlight card design from the hub; properties supplies the quadrant markup."""
    r = highlight_card("Property highlight card",
                       selector=".we-quadrant-highlights .highlight-card",
                       radius="16px", hover_state="property_page_highlight_card_hover")
    r["element"] = "Highlight card — %r" % label
    r["html"] = '<article class="highlight-card"><h3>%s</h3><p>Copy</p></article>' % label
    r["color"]["accent"] = COLORS["red"]
    return r


__all__ = list(_eb.__all__) + ['_highlight_card']
