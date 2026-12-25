"""category_page_locations_card_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_locations_card_01_Default():
    return {"element": "Locations section card", "selector": ".locations-section .office-tile",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["category_page_locations_card_02_HoverLift"]}
