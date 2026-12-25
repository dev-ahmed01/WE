"""Shared imports + city-specific helpers for city element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
city-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _office_tile(label):
    """Navigation card design from the hub; city supplies the office-tile markup."""
    r = navigation_card("Workspace category card", selector=".office-tile",
                        hover_state="city_page_category_card_hover")
    r["element"] = "Workspace category card — %r" % label
    r["html"] = ('<a class="office-tile" href="/%s/"><h3>%s</h3><p>Explore</p></a>'
                 % (label.lower().replace(" ", "-"), label))
    return r


__all__ = list(_eb.__all__) + ['_office_tile']
