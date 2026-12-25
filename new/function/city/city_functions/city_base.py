"""Shared design-system imports and helpers for city element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS  # noqa: E402


def _office_tile(label):
    return {"element": "Workspace category card — %r" % label,
            "selector": ".office-tile",
            "html": '<a class="office-tile" href="/%s/"><h3>%s</h3><p>Explore</p></a>'
                    % (label.lower().replace(" ", "-"), label),
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["city_page_category_card_05_HoverLift"]}

__all__ = [
    "COLORS",
    "_office_tile",
]
