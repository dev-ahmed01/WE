"""Shared design-system imports and helpers for all_locations element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402


def _location_card(code):
    return {"element": "Location card — %s" % code,
            "selector": ".we-location-country .lc-card",
            "html": '<article class="lc-card"><h2>%s</h2>'
                    '<p class="lc-address">Address line…</p>'
                    '<a class="btn btn-line" href="/enquiry/">View location</a></article>' % code,
            "color": {"bg": COLORS["white"], "border": COLORS["line"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["location_page_listing_card_hover"]}

__all__ = [
    "COLORS",
    "button_record",
    "_location_card",
]
