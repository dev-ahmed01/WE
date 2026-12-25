"""Shared imports + all_locations-specific helpers for all_locations element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
all_locations-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _location_card(code):
    """Navigation card design from the hub; all-locations supplies the lc-card markup."""
    r = navigation_card("Location card", selector=".we-location-country .lc-card",
                        hover_state="location_page_listing_card_hover")
    r["element"] = "Location card — %s" % code
    r["html"] = ('<article class="lc-card"><h2>%s</h2>'
                 '<p class="lc-address">Address line…</p>'
                 '<a class="btn btn-line" href="/enquiry/">View location</a></article>' % code)
    return r


__all__ = list(_eb.__all__) + ['_location_card']
